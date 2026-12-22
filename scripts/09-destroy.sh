#!/usr/bin/env bash
source "$(dirname "$0")/common.sh"
owned
[[ ${1:-} == --delete-data ]] || { echo "Add --delete-data to delete the entire lab cluster"; exit 2; }
kind delete cluster --name "$cluster" --kubeconfig "$KUBECONFIG"
rm -f .local/cluster-id .local/kubeconfig
