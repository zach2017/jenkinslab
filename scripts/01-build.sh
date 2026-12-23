#!/usr/bin/env bash
source "$(dirname "$0")/common.sh"
bash scripts/check-context.sh
# Dependency downloads and both unit test suites run during the image builds.
docker compose build
