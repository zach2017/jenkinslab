#!/usr/bin/env bash
source "$(dirname "$0")/common.sh"
owned
k get pods,pvc,services
k get events --sort-by=.lastTimestamp | tail -25
for name in jenkins env-app java python; do k logs deployment/"$name" --tail=25 || true; done
