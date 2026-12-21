#!/usr/bin/env bash
set -euo pipefail
for ((attempt=0; attempt<180; attempt++)); do
  if [[ -s /agent-config/secret ]]; then
    exec java -jar /usr/local/share/agent.jar \
      -url http://controller:8080/ \
      -name lab-agent -secret @/agent-config/secret \
      -webSocket -workDir /home/jenkins/agent
  fi
  sleep 1
done
echo 'Timed out waiting for agent bootstrap configuration' >&2
exit 1
