#!/usr/bin/env bash
source "$(dirname "$0")/common.sh"
owned
[[ ${1:-} == --delete-data ]] || { echo "Add --delete-data to delete the release and its PVCs"; exit 2; }
helm uninstall lab --kube-context "$context" -n env-lab --wait
k delete secret lab-admin --ignore-not-found
