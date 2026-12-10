#!/usr/bin/env bash
# Inicia TechVibe en http://127.0.0.1:8077
set -euo pipefail
cd "$(dirname "$0")"

if [ ! -d .venv ]; then
  echo "Creando entorno virtual…"
  python3 -m venv .venv
fi

.venv/bin/pip install --quiet -r requirements.txt

if [ ! -f data/techvibe.db ]; then
  echo "Cargando datos iniciales…"
  .venv/bin/python -m app.seed
fi

exec .venv/bin/uvicorn app.main:app --host 127.0.0.1 --port "${PORT:-8077}"
