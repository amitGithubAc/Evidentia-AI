# Quick Start Guide - Evidentia AI

## 🚀 Get Started in 3 Steps

### Step 1: Start the Backend API

Open Terminal 1:
```bash
cd Decision_Support_System_with_RAG
poetry run uvicorn src.api.main:app --reload --host 0.0.0.0 --port 8000
```

✅ Backend will be available at: http://localhost:8000
✅ API docs at: http://localhost:8000/docs

### Step 2: Start the Frontend UI

Open Terminal 2:
```bash
cd Decision_Support_System_with_RAG
poetry run streamlit run src/ui/app.py
```

✅ Frontend will open automatically in your browser at: http://localhost:8501

### Step 3: Verify Connection

1. Check the sidebar in the Streamlit UI
2. You should see: **✅ API Connected**
3. If not, check that the API URL in settings is: `http://localhost:8000`

## 🎯 What You Can Do

### Query Documents
1. Click **"Query"** in the sidebar
2. Enter your question (e.g., "What are GDPR requirements?")
3. Optionally set filters (domain, confidence threshold, etc.)
4. Click **"🔎 Query"**
5. View response with citations and confidence score

### Upload Documents
1. Click **"Upload Document"** in the sidebar
2. Select a PDF, DOCX, HTML, or TXT file
3. Click **"⬆️ Upload Document"**
4. Wait for processing confirmation

### Manage Documents
1. Click **"Documents"** in the sidebar
2. View all uploaded documents
3. See document status (pending, processing, indexed, failed)
4. View details or delete documents

## 📋 Prerequisites

- Python 3.10+
- Poetry installed
- Dependencies installed: `poetry install`

## 🔧 Configuration

### Environment Variables
Create a `.env` file with:
```env
GROQ_API_KEYS=your_groq_api_key
ANTHROPIC_API_KEY=your_anthropic_key
QDRANT_HOST=localhost
QDRANT_PORT=6333
```

### API URL
- Default: `http://localhost:8000`
- Can be changed in Streamlit sidebar settings
- For remote API, update the URL in settings

## 🐛 Troubleshooting

### Backend won't start
- Check if port 8000 is available
- Verify dependencies: `poetry install`
- Check for errors in terminal

### Frontend can't connect
- Verify backend is running: `curl http://localhost:8000/health`
- Check API URL in sidebar settings
- Ensure no firewall blocking port 8000

### Upload fails
- Check file type is supported (PDF, DOCX, HTML, TXT)
- Verify file size is under 50 MB
- Check backend logs for errors

## 📚 Documentation

- **API Documentation**: http://localhost:8000/docs
- **Frontend-Backend Integration**: See `FRONTEND_BACKEND_INTEGRATION.md`
- **API Implementation**: See `API_IMPLEMENTATION_SUMMARY.md`
- **API README**: See `src/api/README.md`

## 🎉 You're Ready!

The frontend and backend are fully integrated and ready to use. Start querying your documents!

