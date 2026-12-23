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
  local source_spec selected
  source_spec="${1:-${ENV_URL:-http://env-app:8080/jobs.env}}"
  export LAB_FILE="$PWD/chart/jobs.env"
  if [[ "$source_spec" == repo:* ]]; then
    selected=$(python3 image/source.py "$source_spec") || exit 1
    printf '%s\n' "$selected" >.local/repo.env
    export LAB_FILE="$PWD/.local/repo.env"
    chmod 644 "$LAB_FILE"
    export ENV_URL=http://env-app:8080/jobs.env
  else
    ENV_URL=$(python3 image/source.py "$source_spec") || exit 1
    export ENV_URL
  fi
}
record_source() {
  if [[ "$ENV_URL" != http://env-app:8080/jobs.env ]]; then
    echo remote >".local/$1-source"
  elif [[ "$LAB_FILE" == "$PWD/.local/repo.env" ]]; then
    cp "$LAB_FILE" ".local/$1-expected.env"
    echo repo >".local/$1-source"
  else
    echo default >".local/$1-source"
  fi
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
