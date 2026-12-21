#!/usr/bin/env bash
# Local teaching publisher: immutable fixture releases, no real service management.
set -euo pipefail
umask 077
fail() { printf 'event=rejected reason=%s\n' "$2" >&2; exit "$1"; }
[[ $(uname -s) == Linux && $(id -u) -ne 0 ]] || fail 64 linux-nonroot-required
action=${1:-}; root=${2:-}; version=${3:-}; payload=${4:-}
[[ $action == publish || $action == rollback ]] || fail 64 action
[[ $version =~ ^v[1-9][0-9]*$ ]] || fail 64 version
[[ $root =~ ^/tmp/devops-linuxops\.[A-Za-z0-9_-]+$ ]] || fail 64 root-path
[[ -d $root && ! -L $root && $(stat -c %u "$root") == "$(id -u)" ]] || fail 64 root-owner
[[ -f $root/.linux-devops-owned && ! -L $root/.linux-devops-owned ]] || fail 64 marker
[[ $(cat "$root/.linux-devops-owned") == devops-zoo:linux-ops ]] || fail 64 marker-value
if [[ $action == publish ]]; then
  [[ $# -eq 4 && -f $payload && ! -L $payload ]] || fail 64 payload
else
  [[ $# -eq 3 ]] || fail 64 arguments
fi
for path in releases .deploy.lock; do
  [[ ! -L $root/$path ]] || fail 64 target-symlink
done
if [[ -e $root/current || -L $root/current ]]; then
  [[ -L $root/current ]] || fail 64 current-not-link
  [[ $(readlink "$root/current") =~ ^releases/v[1-9][0-9]*$ ]] || fail 64 current-target
fi
exec 9>"$root/.deploy.lock"
flock -n -E 75 9 || fail 75 lock-busy
mkdir -p "$root/releases"
release="$root/releases/$version"
stage=''; pending=''
cleanup() {
  result=$?
  trap - EXIT
  [[ -z $stage ]] || rm -rf -- "$stage"
  [[ -z $pending ]] || rm -f -- "$pending"
  exit "$result"
}
trap cleanup EXIT
validate_release() {
  [[ -d $release && ! -L $release ]] || fail 65 release-missing
  for name in app.py VERSION SHA256SUMS; do
    [[ -f $release/$name && ! -L $release/$name ]] || fail 65 release-file
  done
  [[ $(cat "$release/VERSION") == "$version" ]] || fail 65 version-metadata
  grep -Eq '^[0-9a-f]{64}  app[.]py$' "$release/SHA256SUMS" || fail 65 checksum-format
  (cd "$release"; sha256sum --check --status SHA256SUMS) || fail 65 checksum
}
if [[ -e $release || -L $release ]]; then
  validate_release
  if [[ $action == publish ]]; then
    cmp -s -- "$payload" "$release/app.py" || fail 65 immutable-release
  fi
elif [[ $action == publish ]]; then
  stage=$(mktemp -d "$root/.stage.XXXXXX")
  cp -- "$payload" "$stage/app.py"
  python3 -I -c 'import ast,sys; ast.parse(open(sys.argv[1]).read())' "$stage/app.py"
  printf '%s\n' "$version" > "$stage/VERSION"
  (cd "$stage"; sha256sum app.py > SHA256SUMS)
  mv -T -- "$stage" "$release"
  stage=''
else
  fail 65 release-missing
fi
if [[ -L $root/current && $(readlink "$root/current") == "releases/$version" ]]; then
  printf 'event=%s version=%s result=noop\n' "$action" "$version"
  exit 0
fi
pending=$(mktemp "$root/.current.XXXXXX")
rm -- "$pending"
ln -s "releases/$version" "$pending"
mv -Tf -- "$pending" "$root/current"
pending=''
printf 'event=%s version=%s result=activated\n' "$action" "$version"
