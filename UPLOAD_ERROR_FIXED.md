# Upload Error Fixed - Navigation Guide

## ✅ Issues Resolved

### 1. HTTP 422 Error Fixed
**Problem:** File upload was failing with HTTP 422 (Unprocessable Entity) error.

**Root Causes:**
- API client was sending `Content-Type: application/json` header for file uploads
- File validation wasn't handling edge cases properly
- Error messages weren't being extracted correctly from API responses

**Solutions Applied:**
1. ✅ Removed `Content-Type: application/json` from session headers (file uploads need `multipart/form-data`)
2. ✅ Improved file validation with better error messages
3. ✅ Enhanced error message extraction from API responses
4. ✅ Added filename validation (check if filename exists)

---

## 📋 Navigation Sequence

### Step 1: Start Application
1. **Backend API** should be running on `http://localhost:8000`
2. **Frontend UI** should be running on `http://localhost:8501`

### Step 2: Verify Services
- Check sidebar: All services should show ✅ (Retrieval, Ingestion, Intelligence)
- API Connection should show "✅ API Connected"

### Step 3: Upload Document
1. Click **"Upload Document"** in sidebar
2. Click **"Browse files"** or drag and drop a file
3. Supported formats: **PDF, DOCX, HTML, TXT** (max 50MB)
4. Click **"⬆️ Upload Document"** button
5. **Expected:** Success message with document details

### Step 4: Query Documents
1. Click **"Query"** in sidebar
2. Enter your question (e.g., "What is GDPR?")
3. Optionally set filters:
   - Domain: Legal, Finance, Operations, Compliance
   - Confidence threshold: 0.0 - 1.0
4. Click **"🔎 Query"** button
5. **Expected:** Evidence-based response with citations

### Step 5: View Documents
1. Click **"Documents"** in sidebar
2. View list of uploaded documents
3. See document status (pending, processing, indexed, failed)

---

## 🔧 Required Inputs & Expected Outputs

### Upload Document (`POST /api/documents`)

**Input:**
- File: PDF, DOCX, HTML, or TXT file (max 50MB)
- File must have valid extension (.pdf, .docx, .html, .txt, .htm)

**Expected Output (Success - 201 Created):**
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "title": "Akka_CV.pdf",
  "file_type": "pdf",
  "status": "pending",
  "uploaded_at": "2025-01-08T12:00:00Z",
  "indexed_at": null,
  "metadata": {
    "source": "Akka_CV.pdf",
    "custom_tags": []
  }
}
```

**Error Output (422 Unprocessable Entity):**
```json
{
  "detail": {
    "error": "VALIDATION_ERROR",
    "message": "File type '.xyz' not allowed. Allowed types: .pdf, .docx, .html, .txt, .htm",
    "details": {
      "field": "file"
    }
  }
}
```

---

### Query Documents (`POST /api/query`)

**Input:**
```json
{
  "query": "What are GDPR requirements?",
  "filters": {
    "domain": ["Legal"],
    "confidence_threshold": 0.7
  },
  "options": {
    "max_sources": 5
  }
}
```

**Expected Output (Success - 200 OK):**
```json
{
  "query_id": "uuid",
  "query_echo": "What are GDPR requirements?",
  "confidence_score": 0.87,
  "summary": "Evidence-based response...",
  "citations": [...],
  "risk_indicators": [...],
  "metadata": {
    "retrieval_time_ms": 450,
    "generation_time_ms": 1200,
    "sources_retrieved": 20,
    "sources_used": 5
  }
}
```

**Error Output (400 Bad Request - Insufficient Evidence):**
```json
{
  "detail": {
    "error": "INSUFFICIENT_EVIDENCE",
    "message": "Not enough relevant evidence found for this query.",
    "details": {
      "confidence": 0.45,
      "sources_retrieved": 0
    }
  }
}
```

---

## 🐛 Troubleshooting

### Upload Still Fails?
1. **Check file type:** Must be PDF, DOCX, HTML, or TXT
2. **Check file size:** Must be under 50MB
3. **Check backend logs:** Look for validation errors
4. **Refresh browser:** Clear cache and try again

### Query Returns "Insufficient Evidence"?
- This is expected if no documents are uploaded yet
- Upload documents first, then query
- Documents need to be indexed (status: "indexed") before they can be queried

### Services Show as Unavailable?
- Restart backend server
- Check that services are initialized in logs
- Verify health endpoint: `http://localhost:8000/health`

---

## 📝 Next Steps

1. **Upload Test Documents:**
   - Upload a PDF or DOCX file
   - Wait for processing (status changes to "indexed")

2. **Test Query:**
   - Query uploaded documents
   - Verify citations and confidence scores

3. **Full Implementation:**
   - Connect Qdrant vector database
   - Implement document processing
   - Connect Anthropic API for generation

---

## ✅ Status

- ✅ Upload endpoint fixed
- ✅ Error handling improved
- ✅ File validation enhanced
- ✅ API client corrected
- ⚠️ Document processing (placeholder - needs Qdrant)
- ⚠️ Query retrieval (placeholder - needs Qdrant)
- ⚠️ Response generation (placeholder - needs Anthropic API)

**The application is now ready for basic document uploads!**

