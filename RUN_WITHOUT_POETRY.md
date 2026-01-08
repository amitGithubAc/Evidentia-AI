# 🚀 Run Commands Without Poetry

## Option 1: Direct Python Commands

### Install Dependencies First
```powershell
pip install streamlit fastapi uvicorn requests pydantic
```

### Run Streamlit Frontend
```powershell
streamlit run src/ui/app.py
```

### Run FastAPI Backend
```powershell
uvicorn src.api.main:app --reload
```

## Option 2: Using Python Module Syntax

### Run Streamlit
```powershell
python -m streamlit run src/ui/app.py
```

### Run Backend
```powershell
python -m uvicorn src.api.main:app --reload
```

## Option 3: Create Virtual Environment (Recommended)

### Setup Virtual Environment
```powershell
# Create virtual environment
python -m venv venv

# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Install dependencies
pip install streamlit fastapi uvicorn requests pydantic
```

### Then Run
```powershell
# Frontend
streamlit run src/ui/app.py

# Backend (in another terminal)
uvicorn src.api.main:app --reload
```

## Quick Commands (No Poetry)

### Frontend Only
```powershell
streamlit run src/ui/app.py
```

### Backend Only
```powershell
uvicorn src.api.main:app --reload --host 0.0.0.0 --port 8000
```

### With Custom Port
```powershell
streamlit run src/ui/app.py --server.port 8501
```

## Install Poetry (Optional)

If you want to use Poetry:

```powershell
# Install Poetry
(Invoke-WebRequest -Uri https://install.python-poetry.org -UseBasicParsing).Content | python -

# Add to PATH (restart PowerShell after this)
$env:Path += ";$env:USERPROFILE\.local\bin"

# Then use
poetry install
poetry run streamlit run src/ui/app.py
```

