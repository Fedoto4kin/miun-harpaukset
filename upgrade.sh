#!/usr/bin/env bash
# Деплой на прод (актуальная схема).
#
# Compose: docker-compose.internal.yml (web + db + client-для-сборки).
# nginx — на хосте (systemd), статика SPA → /var/www/mhkk_client.
#
# На karielan-hub (user krl): passwordless sudo НЕТ. SPA копируем через
# docker alpine (root в контейнере) + chown на текущего пользователя.
# Reload nginx для обновления статики не нужен.
#
# Запуск на сервере из корня репозитория:
#   ./upgrade.sh
#   ./upgrade.sh --skip-frontend
#   ./upgrade.sh --skip-backend
#   ./upgrade.sh --no-npm-install   # только npm run build, без npm install

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT"

COMPOSE=(docker compose -f docker-compose.internal.yml)
WWW_ROOT="${WWW_ROOT:-/var/www/mhkk_client}"
ALPINE_IMAGE="${ALPINE_IMAGE:-alpine:3.20}"

SKIP_FRONTEND=0
SKIP_BACKEND=0
NPM_INSTALL=1

usage() {
  sed -n '2,15p' "$0" | sed 's/^# \?//'
  exit "${1:-0}"
}

# Копирование SPA в WWW_ROOT без host sudo (файлы могли остаться root от старых деплоев).
deploy_spa() {
  local dest="$1"
  if [[ ! -d "$dest" ]]; then
    echo "Нет каталога ${dest} — создайте его (владелец: $(id -un)) и повторите." >&2
    exit 1
  fi
  echo "=== Frontend: копирование в ${dest} (docker ${ALPINE_IMAGE}, без sudo) ==="
  docker run --rm \
    -v "${ROOT}/client/dist:/src:ro" \
    -v "${dest}:/dest" \
    "$ALPINE_IMAGE" \
    sh -c "rm -rf /dest/..?* /dest/.[!.]* /dest/* 2>/dev/null; cp -a /src/. /dest/; chown -R $(id -u):$(id -g) /dest"
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    -h|--help) usage 0 ;;
    --skip-frontend) SKIP_FRONTEND=1; shift ;;
    --skip-backend) SKIP_BACKEND=1; shift ;;
    --no-npm-install) NPM_INSTALL=0; shift ;;
    *)
      echo "Неизвестный аргумент: $1" >&2
      usage 1
      ;;
  esac
done

if [[ ! -f docker-compose.internal.yml ]]; then
  echo "Нет docker-compose.internal.yml — запускайте из корня репозитория." >&2
  exit 1
fi

echo "=== Проверка git ==="
if ! git diff-index --quiet HEAD --; then
  echo "Репозиторий грязный. Закоммитьте или stash перед деплоем." >&2
  exit 1
fi

echo "=== git pull --ff-only ==="
git pull --ff-only

if [[ "$SKIP_BACKEND" -eq 0 ]]; then
  echo "=== Backend: build + up web ==="
  "${COMPOSE[@]}" build web
  "${COMPOSE[@]}" up -d db web

  echo "=== Backend: migrate ==="
  "${COMPOSE[@]}" exec -T web python manage.py migrate

  echo "=== Backend: collectstatic ==="
  "${COMPOSE[@]}" exec -T web python manage.py collectstatic --noinput
else
  echo "=== Backend пропущен (--skip-backend) ==="
fi

if [[ "$SKIP_FRONTEND" -eq 0 ]]; then
  echo "=== Frontend: сборка ==="
  if [[ "$NPM_INSTALL" -eq 1 ]]; then
    "${COMPOSE[@]}" run --rm client npm install
  fi
  "${COMPOSE[@]}" run --rm client npm run build

  if [[ ! -d client/dist ]] || [[ -z "$(ls -A client/dist 2>/dev/null || true)" ]]; then
    echo "client/dist пуст после сборки — прерывание." >&2
    exit 1
  fi

  deploy_spa "$WWW_ROOT"

  # Статика читается с диска — reload nginx не требуется.
  # Passwordless sudo на karielan-hub нет; не блокируем деплой.
  if sudo -n systemctl reload nginx 2>/dev/null; then
    echo "=== host nginx: reload ==="
  else
    echo "=== host nginx: reload пропущен (нет passwordless sudo; для SPA не нужен) ==="
  fi
else
  echo "=== Frontend пропущен (--skip-frontend) ==="
fi

echo "=== Готово ==="
echo "Проверки:"
echo "  curl -I https://karielankieleh.ru/"
echo "  curl -I https://karielankieleh.ru/api/"
