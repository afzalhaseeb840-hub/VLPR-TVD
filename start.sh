#!/usr/bin/env bash
# One-command launcher for VLPR-TVD (macOS / Linux).
# Starts the Django API and the React dev server together.
# Stop everything with Ctrl+C.
set -e
ROOT="$(cd "$(dirname "$0")" && pwd)"
PY="$(command -v python3 || command -v python)"

echo "==> Backend setup"
cd "$ROOT/backend-final"
if [ ! -d ".venv" ]; then
  "$PY" -m venv .venv
fi
# shellcheck disable=SC1091
source .venv/bin/activate
pip install -q --upgrade pip
pip install -q -r requirements.txt
[ -f .env ] || cp .env.example .env
python manage.py migrate --noinput

echo "==> Starting Django API on http://127.0.0.1:8000"
python manage.py runserver 127.0.0.1:8000 &
BACK_PID=$!

echo "==> Frontend setup"
cd "$ROOT/frontend-final"
[ -f .env ] || cp .env.example .env
if [ ! -d "node_modules" ]; then
  npm install
fi
echo "==> Starting React dev server on http://localhost:5173"
npm run dev &
FRONT_PID=$!

trap 'echo; echo "Shutting down..."; kill $BACK_PID $FRONT_PID 2>/dev/null; exit 0' INT TERM
echo
echo "============================================================"
echo " VLPR-TVD is running:"
echo "   Frontend : http://localhost:5173"
echo "   API      : http://127.0.0.1:8000/api/"
echo "   Admin    : http://127.0.0.1:8000/admin/"
echo " Press Ctrl+C to stop both."
echo "============================================================"
wait
