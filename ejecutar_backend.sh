#!/bin/bash
# Ejecuta el backend para que Flutter (incluso desde el emulador) pueda conectarse.
# Requiere: venv activado o que exista .venv en esta carpeta.

cd "$(dirname "$0")"

if [ -d ".venv" ]; then
  source .venv/bin/activate 2>/dev/null || . .venv/Scripts/activate 2>/dev/null
fi

python -m uvicorn app.main:app --reload --port 8000 --host 0.0.0.0
