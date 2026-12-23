#!/usr/bin/env bash
set -euo pipefail
# Reuse the same authenticated queue and checksum checks as the full smoke test.
export IMAGE_ONLY=1
exec "$(dirname "$0")/05-test.sh" "${1:-kind}"
