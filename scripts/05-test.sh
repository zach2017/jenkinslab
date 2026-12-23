#!/usr/bin/env bash
source "$(dirname "$0")/common.sh"
if [[ ${1:-kind} == kind ]]; then
  owned
  export URL=http://127.0.0.1:18080
  kubectl --context "$context" -n env-lab port-forward service/jenkins 18080:8080 >.local/forward.log 2>&1 &
  pid=$!
  trap 'kill "$pid" 2>/dev/null || true' EXIT
  for i in {1..30}; do
    kill -0 "$pid" || { cat .local/forward.log; exit 1; }
    if grep -q 'Forwarding from' .local/forward.log; then break; fi
    sleep 1
  done
  grep -q 'Forwarding from' .local/forward.log
elif [[ $1 == compose ]]; then
  export URL=http://127.0.0.1:8080
else
  exit 2
fi
mode=${1:-kind}
if [[ -z ${EXPECTED:-} && -f ".local/$mode-source" ]]; then
  case "$(cat ".local/$mode-source")" in
    remote) export REMOTE_DEFAULTS=1 ;;
    repo) export EXPECTED=".local/$mode-expected.env" ;;
  esac
fi
ready
python3 scripts/verify.py
