#!/usr/bin/env bash
source "$(dirname "$0")/common.sh"
prepare "${1:-}"
docker compose up -d --build
scripts/05-test.sh compose
