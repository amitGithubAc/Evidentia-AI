# Evidentia AI - API Usage Guide

## ✅ Error Resolution

The "Retrieval service is not initialized" error has been fixed by:
1. Creating service implementations in `src/retrieval/`, `src/ingestion/`, and `src/intelligence/`
2. Updating `src/api/main.py` to initialize services on startup
3. Updating `src/api/dependencies.py` to use actual service classes

**Action Required:** Restart your backend server to apply changes.

---

## 📥 Required Inputs

### 1. Query Endpoint (`POST /api/query`)

**Request Body:**
```json
{
  "query": "What are GDPR data retention requirements?",
  "filters": {
    "date_range": null,
    "domain": ["Legal"],
    "risk_category": ["Regulatory Compliance"],
    "confidence_threshold": 0.7
  },
  "options": {
    "max_sources": 5,
    "include_reasoning": false
  }
}
```

**Required Fields:**
- `query` (string, 1-1000 characters): Your question about the documents

**Optional Fields:**
- `filters.date_range`: Tuple of datetime objects `[start_date, end_date]`
- `filters.domain`: List of domains `["Legal", "Finance", "Operations", "Compliance"]`
- `filters.risk_category`: List of risk categories
- `filters.confidence_threshold`: Float between 0.0 and 1.0 (default: 0.7)
- `options.max_sources`: Integer between 1 and 20 (default: 5)
- `options.include_reasoning`: Boolean (default: false)

---

### 2. Document Upload Endpoint (`POST /api/documents/upload`)

**Request:**
- Method: `POST`
- Content-Type: `multipart/form-data`
- Body:
  - `file`: File upload (PDF, DOCX, HTML, TXT)
  - `metadata` (optional): JSON string with document metadata

**Example using curl:**
```bash
curl -X POST "http://localhost:8000/api/documents/upload" \
  -F "file=@document.pdf" \
  -F 'metadata={"author": "John Doe", "domain": "Legal"}'
```

**Required:**
- `file`: Document file (max 50MB)

**Optional Metadata:**
- `author`: Document author
- `source`: Document source name
- `date_published`: ISO 8601 datetime string
- `domain`: One of "Legal", "Finance", "Operations", "Compliance"
- `risk_categories`: List of risk category strings
- `custom_tags`: List of custom tag strings

---

### 3. Health Check (`GET /health`)

**Request:**
- Method: `GET`
- URL: `http://localhost:8000/health`

**No input required** - Returns service status

---

## 📤 Expected Outputs

### 1. Query Response (`POST /api/query`)

**Success Response (200 OK):**
```json
{
  "query_id": "550e8400-e29b-41d4-a716-446655440000",
  "query_echo": "What are GDPR data retention requirements?",
  "confidence_score": 0.87,
  "summary": "Based on evidence, GDPR requires that personal data be retained only for as long as necessary [1]. Organizations must define retention periods [2][3].",
  "risk_indicators": [
    {
      "category": "Regulatory Compliance",
      "severity": "high",
      "description": "GDPR requires explicit retention policies",
      "supporting_citation_ids": ["cit_1", "cit_2"]
    }
  ],
  "citations": [
    {
      "id": "cit_1",
      "document_id": "550e8400-e29b-41d4-a716-446655440000",
      "document_title": "GDPR Official Text",
      "chunk_id": "chunk_0",
      "excerpt": "Article 5 of the GDPR states that personal data shall be processed lawfully...",
      "page_number": 1,
      "confidence_score": 0.95,
      "retrieved_at": "2025-01-08T12:00:00Z",
      "metadata": {
        "author": "European Commission",
        "source": "GDPR Official Text",
        "domain": "Legal",
        "risk_categories": ["Data Privacy", "Regulatory Compliance"]
      }
    }
  ],
  "reasoning_trace": null,
  "metadata": {
    "retrieval_time_ms": 450,
    "generation_time_ms": 1200,
    "sources_retrieved": 20,
    "sources_used": 5,
    "model_used": "claude-sonnet-4-20250514"
  }
}
```

**Error Responses:**

**Insufficient Evidence (400 Bad Request):**
```json
{
  "error": "INSUFFICIENT_EVIDENCE",
  "message": "Not enough relevant evidence found for this query. Try rephrasing or adjusting filters.",
  "details": {
    "confidence": 0.45,
    "sources_retrieved": 2
  }
}
```

**Service Unavailable (503 Service Unavailable):**
```json
{
  "error": "SERVICE_UNAVAILABLE",
  "message": "Retrieval service is not initialized",
  "details": {}
}
```

---

### 2. Document Upload Response (`POST /api/documents/upload`)

**Success Response (200 OK):**
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "title": "GDPR Official Text",
  "file_type": "pdf",
  "status": "indexed",
  "uploaded_at": "2025-01-08T12:00:00Z",
  "indexed_at": "2025-01-08T12:00:05Z",
  "metadata": {
    "author": "European Commission",
    "source": "GDPR Official Text",
    "date_published": "2016-04-27T00:00:00Z",
    "domain": "Legal",
    "risk_categories": ["Data Privacy", "Regulatory Compliance"],
    "custom_tags": ["EU", "Regulation"],
    "page_count": 88,
    "word_count": 55000
  }
}
```

**Error Response (400 Bad Request):**
```json
{
  "error": "VALIDATION_ERROR",
  "message": "File type not supported. Allowed types: pdf, docx, html, txt",
  "details": {}
}
```

---

### 3. Health Check Response (`GET /health`)

**Success Response (200 OK):**
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "timestamp": "2025-01-08T12:00:00Z",
  "services": {
    "retrieval": "available",
    "ingestion": "available",
    "intelligence": "available"
  }
}
```

**When services are not initialized:**
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "timestamp": "2025-01-08T12:00:00Z",
  "services": {
    "retrieval": "unavailable",
    "ingestion": "unavailable",
    "intelligence": "unavailable"
  }
}
```

---

## 🔧 Current Implementation Status

### ✅ Implemented
- Service initialization framework
- Health check endpoints
- API structure and routing
- Error handling
- Request/response models

### ⚠️ Partially Implemented (Placeholders)
- **RetrievalService**: Service class exists but retrieval logic needs Qdrant integration
- **IngestionService**: Service class exists but document processing needs implementation
- **IntelligenceService**: Service class exists but LLM generation needs Anthropic integration

### 📝 Next Steps for Full Functionality

1. **Qdrant Setup:**
   ```bash
   docker run -p 6333:6333 qdrant/qdrant
   ```

2. **Environment Variables (.env):**
   ```env
   GROQ_API_KEYS=your_groq_api_key
   ANTHROPIC_API_KEY=your_anthropic_key
   QDRANT_HOST=localhost
   QDRANT_PORT=6333
   ```

3. **Implement Service Logic:**
   - Connect RetrievalService to Qdrant
   - Implement document processing in IngestionService
   - Connect IntelligenceService to Anthropic Claude API

---

## 🚀 Quick Test

**Test Health Check:**
```bash
curl http://localhost:8000/health
```

**Test Query (will return error until services are fully implemented):**
```bash
curl -X POST "http://localhost:8000/api/query" \
  -H "Content-Type: application/json" \
  -d '{"query": "What is GDPR?"}'
```

---

## 📚 API Documentation

Full interactive API documentation available at:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

