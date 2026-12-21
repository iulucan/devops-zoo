# Capstone · healthy inside, broken outside

[Practice studio](README.md) · [Networking station](05-networking.md) ·
[Storage station](06-storage.md) · [Progress sheet](progress-template.md)

**Mission:** explain a healthy container with a broken host URL, correct the
smallest configuration error, and retain a note across container replacement.
Use the [shared setup](README.md#shared-setup) in the same Bash session. This is
a manual challenge using the existing fixture, not an automatically graded test.

## 1 · Create the controlled failure

The following starts only your prefixed container and disposable volume:

```bash
: "${DOCKER_PRACTICE_ID:?Complete shared setup}"
: "${DOCKER_PRACTICE_IMAGE:?Complete shared setup}"
docker volume create "$DOCKER_PRACTICE_ID-cap-data"
docker run -d --name "$DOCKER_PRACTICE_ID-cap" \
  --read-only --tmpfs /tmp --cap-drop ALL --security-opt no-new-privileges \
  --mount "type=volume,src=$DOCKER_PRACTICE_ID-cap-data,dst=/data" \
  -p 127.0.0.1::8001 "$DOCKER_PRACTICE_IMAGE"
docker inspect "$DOCKER_PRACTICE_ID-cap" --format '{{.State.Health.Status}}'
docker port "$DOCKER_PRACTICE_ID-cap"
```

Wait until health is `healthy` by repeating the inspect command. Record the
published host address for container port 8001. Try the host request with a bound:

```bash
DOCKER_PRACTICE_ADDRESS="$(docker port "$DOCKER_PRACTICE_ID-cap" 8001/tcp)"
if curl --fail --max-time 3 "http://$DOCKER_PRACTICE_ADDRESS/healthz"; then
  printf 'Unexpected success: recheck the actual mapping and process ports.\n'
else
  printf 'Observed the intended host-request failure; diagnose before changing code.\n'
fi
```

The exact connection error text can vary. Explain why a failed host request and
an internally healthy application can be true simultaneously.

## 2 · Preserve evidence and a note

Use logs/configuration to identify the internal listen port. Store a nonsecret
note through the running container, even while the host request is broken:

```bash
docker logs --tail 20 "$DOCKER_PRACTICE_ID-cap"
docker exec "$DOCKER_PRACTICE_ID-cap" python -c \
  "from pathlib import Path; Path('/data/message.txt').write_text('capstone note\\n')"
```

Predict which object must survive to retain that note when you replace the
container. Do not rebuild the application before identifying the mismatch.

<details>
<summary>Reveal the diagnosis</summary>

The fixture listens on **8000** and probes its own 8000 endpoint. The host mapping
forwards to **8001**, where that process is not serving. Internal health therefore
does not test the failing publication. Correct the container-side mapping; keep
the same named data volume. An image rebuild cannot repair a runtime port typo.

</details>

## 3 · Correct one setting, then verify both behaviors

Try writing the replacement command first.

<details>
<summary>Reveal the scoped replacement and verification</summary>

```bash
docker rm -f "$DOCKER_PRACTICE_ID-cap"
docker run -d --name "$DOCKER_PRACTICE_ID-cap" \
  --read-only --tmpfs /tmp --cap-drop ALL --security-opt no-new-privileges \
  --mount "type=volume,src=$DOCKER_PRACTICE_ID-cap-data,dst=/data" \
  -p 127.0.0.1::8000 "$DOCKER_PRACTICE_IMAGE"
docker inspect "$DOCKER_PRACTICE_ID-cap" --format '{{.State.Health.Status}}'
# Wait/repeat inspect until healthy before requesting HTTP.
DOCKER_PRACTICE_ADDRESS="$(docker port "$DOCKER_PRACTICE_ID-cap" 8000/tcp)"
curl --fail --max-time 3 "http://$DOCKER_PRACTICE_ADDRESS/healthz"
curl --fail --max-time 3 "http://$DOCKER_PRACTICE_ADDRESS/message"
```

Expect `ok` and `capstone note` respectively. The published host port may change
on recreation, so inspect it again. The retained volume supplies the note; the
new container does not inherit the old container's writable layer.

</details>

## 4 · Clean up and explain

```bash
docker rm -f "$DOCKER_PRACTICE_ID-cap"
docker volume rm "$DOCKER_PRACTICE_ID-cap-data"
unset DOCKER_PRACTICE_ADDRESS
```

The shared image is used by other stations; remove it only when the entire
practice session is finished. Inspect your exact owned names if you interrupt a
step; these commands are not cleanup instructions for another application.

| Acceptance | Your observation |
| --- | --- |
| Initial container became healthy but host HTTP failed | |
| Diagnosis identifies the actual destination-port mismatch | |
| Replacement serves `/healthz` and the retained `/message` | |
| Host port was inspected again after replacement | |
| Owned container and volume were removed | |

> [!TIP]
> Separate source/build identity, process health, network publication and stored
> data. A single green indicator rarely verifies the complete user request path.

The [existing automated lab](../labs/README.md) checks related HTTP/network/storage
behaviors independently. Completing its CI run does not mark this manual capstone
or your personal explanation as completed.
