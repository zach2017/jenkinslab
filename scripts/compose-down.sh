#!/usr/bin/env bash
source "$(dirname "$0")/common.sh"
if [[ ${1:-} == --delete-data ]]; then docker compose down --volumes; else docker compose down; fi
