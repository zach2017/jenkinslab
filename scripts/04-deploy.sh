#!/usr/bin/env bash
source "$(dirname "$0")/common.sh"
owned
prepare "${1:-}"
k create namespace env-lab --dry-run=client -o yaml | k apply -f -
k create secret generic lab-admin --from-file=admin=.local/admin --dry-run=client -o yaml | k apply -f -
helm upgrade --install lab ./chart --namespace env-lab --kube-context "$context" \
  --set-file "jobDefaults=$LAB_FILE" \
  --set-string envUrl="$ENV_URL" --set-string revision="$(date +%s)" --wait --timeout 7m
k get pods,services,pvc
record_source kind
