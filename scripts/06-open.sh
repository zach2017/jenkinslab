#!/usr/bin/env bash
source "$(dirname "$0")/common.sh"
owned
k port-forward service/jenkins 8080:8080
