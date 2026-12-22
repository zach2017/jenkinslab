#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
cluster=env-lab
export KUBECONFIG="$PWD/.local/kubeconfig"
context=kind-env-lab
k() { kubectl --context "$context" -n env-lab "$@"; }
prepare() {
  mkdir -p .local
  chmod 700 .local
  if [[ ! -s .local/admin ]]; then
    (umask 077; openssl rand -hex 24 > .local/admin)
  fi
  # Allow the unprivileged Compose UID to read the one bind-mounted file.
  chmod 644 .local/admin
  export ENV_URL="${1:-${ENV_URL:-http://env-app:8080/jobs.env}}"
  [[ "$ENV_URL" =~ ^(https://[a-zA-Z0-9.-]+(:[0-9]+)?/[a-zA-Z0-9_./-]+|http://env-app:8080/jobs.env)$ ]] || {
    echo "Use an HTTPS URL with a simple path or the default internal URL" >&2; exit 1;
  }
}
owned() {
  [[ -s .local/cluster-id && "$(docker inspect --format '{{.Id}}' env-lab-control-plane)" == "$(cat .local/cluster-id)" ]] || {
    echo "This directory does not own this kind cluster" >&2; exit 1;
  }
}
ready() {
  for i in {1..150}; do
    if curl --noproxy '*' -fsS --max-time 3 "$URL/login" >/dev/null 2>&1; then return; fi
    sleep 2
  done
  echo "Controller unavailable at $URL" >&2; exit 1
}
