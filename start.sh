#!/bin/sh

# --reload runs a single process, so it cannot be combined with --workers.
if [ "${UVICORN_RELOAD:-0}" = "1" ]; then
  set -- --reload --reload-dir /app/app
else
  set -- --workers "${FASTAPI_WORKERS:-1}"
fi

exec uvicorn app.main:app \
  --host 0.0.0.0 \
  --port "${SERVICE_PORT:-8000}" \
  "$@"
