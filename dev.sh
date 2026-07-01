#!/usr/bin/env bash
# Start the Retain backend + frontend for local development.
set -e

ROOT="$(cd "$(dirname "$0")" && pwd)"

# Backend
if [ ! -d "$ROOT/backend/.venv" ]; then
  echo ">> Creating backend venv"
  python3 -m venv "$ROOT/backend/.venv"
  "$ROOT/backend/.venv/bin/python" -m pip install --upgrade pip -q
  "$ROOT/backend/.venv/bin/pip" install -r "$ROOT/backend/requirements.txt" -q
fi
if [ ! -f "$ROOT/backend/.env" ]; then
  cp "$ROOT/backend/.env.example" "$ROOT/backend/.env"
  echo ">> Copied backend/.env.example -> backend/.env (defaults to no AI)"
fi

echo ">> Starting backend on :8000"
( cd "$ROOT/backend" && exec ./.venv/bin/python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload ) &
BACK_PID=$!

echo ">> Starting frontend on :5173"
( cd "$ROOT/frontend" && exec npm run dev ) &
FRONT_PID=$!

trap "kill $BACK_PID $FRONT_PID 2>/dev/null; exit" INT TERM
wait