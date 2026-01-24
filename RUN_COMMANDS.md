# 🚀 Run Commands for Evidentia AI

## Streamlit Frontend

### Basic Command (with Poetry)
```bash
poetry run streamlit run src/ui/app.py
```

### Basic Command (without Poetry)
```bash
streamlit run src/ui/app.py
```

### With Custom Port
```bash
poetry run streamlit run src/ui/app.py --server.port 8501
```

### With Custom Host and Port
```bash
poetry run streamlit run src/ui/app.py --server.address 0.0.0.0 --server.port 8501
```

## FastAPI Backend

### Basic Command (with Poetry)
```bash
poetry run uvicorn src.api.main:app --reload
```

### With Custom Host and Port
```bash
poetry run uvicorn src.api.main:app --reload --host 0.0.0.0 --port 8000
```

### Production Mode (without reload)
```bash
poetry run uvicorn src.api.main:app --host 0.0.0.0 --port 8000
```

## Run Both Services

### Option 1: Two Separate Terminals

**Terminal 1 - Backend:**
```bash
poetry run uvicorn src.api.main:app --reload --host 0.0.0.0 --port 8000
```

**Terminal 2 - Frontend:**
```bash
poetry run streamlit run src/ui/app.py
```

### Option 2: Use Startup Scripts

**Windows:**
```bash
start.bat
```

**Linux/Mac:**
```bash
chmod +x start.sh
./start.sh
```

**Python (Cross-platform):**
```bash
python start_app.py
```

## Quick Reference

| Service | Command | URL |
|---------|---------|-----|
| Frontend | `poetry run streamlit run src/ui/app.py` | http://localhost:8501 |
| Backend | `poetry run uvicorn src.api.main:app --reload` | http://localhost:8000 |
| API Docs | (Backend must be running) | http://localhost:8000/docs |

## Command Comparison

Your example:
```bash
streamlit run ai_interviewer/ui/app.py
```

Equivalent for this project:
```bash
streamlit run src/ui/app.py
```

Or with Poetry:
```bash
poetry run streamlit run src/ui/app.py
```

## Environment Variables

Make sure you have a `.env` file with:
```env
GROQ_API_KEYS=your_groq_api_key_here
ANTHROPIC_API_KEY=your_key_here
QDRANT_HOST=localhost
QDRANT_PORT=6333
```

## Troubleshooting

### Port Already in Use
If port 8501 is in use, use a different port:
```bash
poetry run streamlit run src/ui/app.py --server.port 8502
```

### Module Not Found
Make sure you're in the project root directory:
```bash
cd D:\Freelancing\Decision_Support_System_with_RAG
```

### Dependencies Not Installed
```bash
poetry install
```

