#!/usr/bin/env bash
source "$(dirname "$0")/common.sh"
scripts/00-check.sh
scripts/01-build.sh
scripts/02-cluster.sh
scripts/03-load.sh
scripts/04-deploy.sh "${1:-}"
scripts/05-test.sh kind
