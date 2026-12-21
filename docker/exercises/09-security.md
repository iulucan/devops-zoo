# 09 · Runtime restrictions and secrets

[Practice studio](README.md) · [Quick round](quick-check.md) · [Progress sheet](progress-template.md)

> **Focus:** Explain what each control changes and what it leaves to other controls.
>
> **Round:** D00-09.1–5 · 5 questions · up to 10 self-assessment points.

Read/predict without an Engine. To run the mini challenge, use the same Bash session
and owned local Linux-container Engine as the [shared setup](README.md#shared-setup).

## Predict before opening the answer

### D00-09.1 · Non-root or rootless?

The image uses UID 10001. Does this prove the Docker daemon runs rootless?

<details>
<summary>Reveal answer and reasoning</summary>

No. The application user and daemon privilege model are separate controls. Running a non-root application is useful even with a rootful daemon, but it does not change the daemon’s identity.

</details>

### D00-09.2 · Where may writes go?

With `--read-only --tmpfs /tmp`, why can `/tmp/note` work while `/data/note` fails if no data volume is mounted?

<details>
<summary>Reveal answer and reasoning</summary>

The root filesystem is read-only, while /tmp is an explicitly writable mount. The image’s /data belongs to UID 10001, so an EROFS failure there can distinguish the readonly control from an ordinary ownership problem.

</details>

### D00-09.3 · Keep credentials out of layers

A Dockerfile copies a token, uses it and deletes it in a later instruction. Is the token safely removed from the image history?

<details>
<summary>Reveal answer and reasoning</summary>

No. Removing a later visible file does not erase earlier layer content or other recorded output. Use a scoped secret mechanism and keep credentials out of copied build inputs and logs.

</details>

### D00-09.4 · The Docker socket shortcut

Why is mounting the host Docker socket not an ordinary convenience mount for an untrusted application?

<details>
<summary>Reveal answer and reasoning</summary>

It exposes the Engine control interface and can grant extensive authority over the daemon host. Application UID settings do not compensate for giving the process that control channel.

</details>

### D00-09.5 · A pinned image

What extra work is still needed after selecting an immutable base digest?

<details>
<summary>Reveal answer and reasoning</summary>

Review publisher/source, supported platform, dependencies and security updates; test the resulting image and runtime. A fixed input does not acquire future fixes automatically, and a scanner result is not a universal proof of safety.

</details>

## Mini challenge

Demonstrate the distinction using the image’s non-root-owned /data path:

```bash
: "${DOCKER_PRACTICE_IMAGE:?Complete shared setup}"
docker run --rm -i --read-only --tmpfs /tmp   --cap-drop ALL --security-opt no-new-privileges   "$DOCKER_PRACTICE_IMAGE" python - <<'PYTHON'
import errno
import os
from pathlib import Path
assert os.getuid() == 10001
try:
    Path('/data/not-allowed.txt').write_text('x')
except OSError as error:
    assert error.errno == errno.EROFS, error
else:
    raise AssertionError('root filesystem write unexpectedly succeeded')
Path('/tmp/allowed.txt').write_text('ok')
print('PASS non-root, readonly root and writable tmpfs')
PYTHON
```

<details>
<summary>Compare your observation and cleanup</summary>

Expect the PASS line. The one-off container and its tmpfs disappear on exit. This test concerns selected filesystem/UID behavior; it is not a security audit of all possible host access or network paths.

</details>

> [!TIP]
> Test a control against a path the UID could otherwise write. A generic Permission denied message alone may only demonstrate file ownership.

## Read further

- [Security notes](../reference/security.md)
- [Rootless daemon](https://docs.docker.com/engine/security/rootless/)
- [Build credential handling](https://docs.docker.com/build/building/secrets/)

---

[← 08](08-registries.md) · [Practice studio](README.md) · [10 →](10-troubleshooting.md)
