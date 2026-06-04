#!/usr/bin/env bash
# Start both the FastAPI backend and the Vite frontend dev server.
# Run from the pandas-platform/ root: ./start.sh

set -e
cd "$(dirname "$0")"

# Activate venv
source venv/bin/activate

# Find a free port for the backend (8002 if 8000/8001 are taken)
for PORT in 8000 8001 8002 8003; do
  if ! lsof -i ":$PORT" -sTCP:LISTEN -t >/dev/null 2>&1; then
    BACKEND_PORT=$PORT
    break
  fi
done

echo "Starting backend on port $BACKEND_PORT..."

# Patch vite config to point at the right backend port
sed -i '' "s|target: 'http://localhost:[0-9]*'|target: 'http://localhost:$BACKEND_PORT'|" frontend/vite.config.js

# Start backend in background
uvicorn backend.main:app --port "$BACKEND_PORT" --log-level info &
BACKEND_PID=$!

# Start frontend
echo "Starting frontend..."
cd frontend && npm run dev &
FRONTEND_PID=$!

echo ""
echo "  Backend:  http://localhost:$BACKEND_PORT"
echo "  Frontend: http://localhost:5173 (or 5174 if 5173 is taken)"
echo ""
echo "  Press Ctrl+C to stop both servers."

# Wait for Ctrl+C
trap "kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; echo 'Servers stopped.'" INT
wait
