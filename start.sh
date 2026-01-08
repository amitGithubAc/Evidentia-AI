#!/bin/bash

echo "============================================================"
echo "  Evidentia AI - Starting Services"
echo "============================================================"
echo ""

# Check if poetry is available
if ! command -v poetry &> /dev/null; then
    echo "ERROR: Poetry is not installed"
    echo "Please install Poetry: https://python-poetry.org/docs/#installation"
    exit 1
fi

# Start backend in background
echo "🚀 Starting Backend API..."
poetry run uvicorn src.api.main:app --reload --host 0.0.0.0 --port 8000 &
BACKEND_PID=$!

# Wait for backend to start
sleep 3

# Start frontend
echo "🎨 Starting Streamlit Frontend..."
poetry run streamlit run src/ui/app.py &
FRONTEND_PID=$!

echo ""
echo "============================================================"
echo "  ✅ Services Started!"
echo "============================================================"
echo ""
echo "📍 Backend API: http://localhost:8000"
echo "📍 API Docs: http://localhost:8000/docs"
echo "📍 Frontend UI: http://localhost:8501"
echo ""
echo "Press Ctrl+C to stop all services"
echo "============================================================"
echo ""

# Open browser
sleep 2
if command -v xdg-open &> /dev/null; then
    xdg-open http://localhost:8501
elif command -v open &> /dev/null; then
    open http://localhost:8501
fi

# Wait for interrupt
trap "echo ''; echo '🛑 Stopping services...'; kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; exit" INT

wait

