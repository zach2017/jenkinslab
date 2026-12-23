#!/usr/bin/env bash
source "$(dirname "$0")/common.sh"
bash scripts/check-context.sh
prepare "${1:-}"
docker compose up -d --build
record_source compose
scripts/05-test.sh compose
