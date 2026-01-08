# 🚀 Go Live - Evidentia AI

## Quick Start Options

### Option 1: Use Startup Script (Recommended)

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

This will automatically:
- ✅ Start the backend API
- ✅ Start the Streamlit frontend
- ✅ Open your browser to the UI

### Option 2: Manual Start (Two Terminals)

**Terminal 1 - Backend:**
```bash
poetry run uvicorn src.api.main:app --reload --host 0.0.0.0 --port 8000
```

**Terminal 2 - Frontend:**
```bash
poetry run streamlit run src/ui/app.py
```

### Option 3: Streamlit Only (If Backend Already Running)

If your backend is already running:
```bash
poetry run streamlit run src/ui/app.py
```

## 🌐 Access Points

Once running, access:

- **Frontend UI**: http://localhost:8501
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

## ✅ Verification

1. **Check Backend**: Open http://localhost:8000/health
   - Should return: `{"status": "healthy", ...}`

2. **Check Frontend**: Open http://localhost:8501
   - Sidebar should show: "✅ API Connected"

3. **Test Query**: 
   - Go to Query page
   - Enter a test query
   - Click "Query"

## 🎯 What You'll See

### Streamlit UI Features:
- 🧠 **Header**: Evidentia AI branding
- 📊 **Sidebar**: 
  - Settings (API URL configuration)
  - API connection status
  - Navigation (Query, Upload Document, Documents)
  - About section

### Pages:
1. **Query**: Ask questions about your documents
2. **Upload Document**: Upload PDF, DOCX, HTML, TXT files
3. **Documents**: View and manage uploaded documents

## 🔧 Troubleshooting

### Port Already in Use
If port 8000 or 8501 is already in use:
```bash
# Kill process on port 8000
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# Kill process on port 8501
netstat -ano | findstr :8501
taskkill /PID <PID> /F
```

### Backend Not Starting
- Check if dependencies are installed: `poetry install`
- Verify Python version: `python --version` (should be 3.10+)
- Check for errors in terminal

### Frontend Can't Connect
- Verify backend is running: `curl http://localhost:8000/health`
- Check API URL in sidebar settings
- Ensure no firewall blocking

## 📝 Next Steps

1. **Upload Documents**: Go to Upload Document page and upload some test files
2. **Query Documents**: Go to Query page and ask questions
3. **View Results**: See citations, confidence scores, and risk indicators

## 🎉 You're Live!

Your Evidentia AI application is now running and ready to use!

