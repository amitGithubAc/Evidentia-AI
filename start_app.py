"""Startup script to launch both backend and frontend."""

import subprocess
import sys
import time
import webbrowser
from pathlib import Path


def check_backend():
    """Check if backend is running."""
    import requests
    try:
        response = requests.get("http://localhost:8000/health", timeout=2)
        return response.status_code == 200
    except:
        return False


def start_backend():
    """Start the FastAPI backend."""
    print("🚀 Starting FastAPI backend...")
    backend_process = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "src.api.main:app", "--reload", "--host", "0.0.0.0", "--port", "8000"],
        cwd=Path(__file__).parent
    )
    return backend_process


def start_frontend():
    """Start the Streamlit frontend."""
    print("🎨 Starting Streamlit frontend...")
    frontend_process = subprocess.Popen(
        [sys.executable, "-m", "streamlit", "run", "src/ui/app.py"],
        cwd=Path(__file__).parent
    )
    return frontend_process


def main():
    """Main function to start both services."""
    print("=" * 60)
    print("🧠 Evidentia AI - Starting Services")
    print("=" * 60)
    print()
    
    # Check if backend is already running
    if check_backend():
        print("✅ Backend API is already running on http://localhost:8000")
        backend_process = None
    else:
        backend_process = start_backend()
        print("⏳ Waiting for backend to start...")
        time.sleep(3)
    
    # Start frontend
    frontend_process = start_frontend()
    
    print()
    print("=" * 60)
    print("✅ Services Started!")
    print("=" * 60)
    print()
    print("📍 Backend API: http://localhost:8000")
    print("📍 API Docs: http://localhost:8000/docs")
    print("📍 Frontend UI: http://localhost:8501")
    print()
    print("Press Ctrl+C to stop all services")
    print("=" * 60)
    print()
    
    # Open browser after a delay
    time.sleep(2)
    try:
        webbrowser.open("http://localhost:8501")
    except:
        pass
    
    # Wait for processes
    try:
        if backend_process:
            backend_process.wait()
        frontend_process.wait()
    except KeyboardInterrupt:
        print("\n🛑 Stopping services...")
        if backend_process:
            backend_process.terminate()
        frontend_process.terminate()
        print("✅ Services stopped")


if __name__ == "__main__":
    main()

