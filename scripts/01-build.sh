#!/usr/bin/env bash
source "$(dirname "$0")/common.sh"
# Dependency downloads and both unit test suites run during the image builds.
docker compose build
