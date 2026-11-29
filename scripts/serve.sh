#!/bin/sh
# Run the Yii frontend and backend together from the project root.
set -eu
cd "$(dirname "$0")/.."
if [ -n "${PHP_BIN:-}" ]; then
    php_bin="$PHP_BIN"
elif command -v php >/dev/null 2>&1; then
    php_bin="php"
elif [ -x "$PWD/runtime/php-conda/bin/php" ]; then
    php_bin="$PWD/runtime/php-conda/bin/php"
else
    printf '%s\n' 'PHP 8.2+ is required. Install PHP or set PHP_BIN to its executable.' >&2
    exit 1
fi
if ! command -v "$php_bin" >/dev/null 2>&1; then
    printf 'PHP executable not found: %s\n' "$php_bin" >&2
    exit 1
fi
frontend_port="${OBS_FRONTEND_PORT:-8080}"
backend_port="${OBS_BACKEND_PORT:-8083}"
export OBS_BACKEND_URL="http://127.0.0.1:$backend_port/admin"
export OBS_FRONTEND_URL="http://127.0.0.1:$frontend_port/"
"$php_bin" -S "127.0.0.1:$backend_port" -t backend/web backend/web/router.php &
backend_pid=$!
trap 'kill "$backend_pid" 2>/dev/null || true' EXIT HUP INT TERM
"$php_bin" -S "127.0.0.1:$frontend_port" -t frontend/web frontend/web/router.php
