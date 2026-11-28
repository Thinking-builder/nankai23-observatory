#!/bin/sh
# Run the Yii frontend and backend together from the project root.
set -eu
cd "$(dirname "$0")/.."
php_bin="${PHP_BIN:-php}"
frontend_port="${OBS_FRONTEND_PORT:-8080}"
backend_port="${OBS_BACKEND_PORT:-8083}"
export OBS_BACKEND_URL="http://127.0.0.1:$backend_port/admin"
export OBS_FRONTEND_URL="http://127.0.0.1:$frontend_port/"
"$php_bin" -S "127.0.0.1:$backend_port" -t backend/web backend/web/router.php &
backend_pid=$!
trap 'kill "$backend_pid" 2>/dev/null || true' EXIT HUP INT TERM
"$php_bin" -S "127.0.0.1:$frontend_port" -t frontend/web frontend/web/router.php
