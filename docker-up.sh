#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT"
if docker compose version &>/dev/null; then
  DC=(docker compose)
elif command -v docker-compose &>/dev/null; then
  DC=(docker-compose)
else
  echo "Install Docker Compose plugin (docker compose) or docker-compose." >&2
  exit 1
fi

if ! docker info &>/dev/null; then
  echo "Docker is not reachable. Try: sudo usermod -aG docker \"\$USER\" (then re-login) or run:" >&2
  echo "  sudo docker compose -f docker/docker-compose.yml up --build" >&2
  exit 1
fi

exec "${DC[@]}" -f docker/docker-compose.yml up --build "$@"
