#!/usr/bin/env bash
source "$(dirname "$0")/common.sh"
bash scripts/check-context.sh
for cmd in docker openssl curl python3; do command -v "$cmd"; done
docker info >/dev/null
docker compose version
docker compose config --quiet
if [[ ${1:-kind} == kind ]]; then
  for cmd in kind kubectl helm; do command -v "$cmd"; done
  helm lint chart
  helm template lab chart >/dev/null
fi
