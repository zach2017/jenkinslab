#!/usr/bin/env bash
source "$(dirname "$0")/common.sh"
prepare
if kind get clusters | grep -Fxq "$cluster"; then
  owned
  kind export kubeconfig --name "$cluster" --kubeconfig "$KUBECONFIG"
else
  kind create cluster --config kind.yaml --name "$cluster" --kubeconfig "$KUBECONFIG" --wait 180s
  docker inspect --format '{{.Id}}' env-lab-control-plane >.local/cluster-id
fi
k get nodes
