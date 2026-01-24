# Evidentia AI - Complete Project Explanation

## 📖 Project Overview

**Evidentia AI** is an **Evidence-Based Decision Support System (DSS)** powered by **Retrieval-Augmented Generation (RAG)**. Unlike traditional chatbots, Evidentia AI is designed to provide **100% evidence-grounded responses** with full traceability to source documents.

### Core Philosophy

**Evidentia AI is NOT a chatbot.** It is an **intelligence platform** that:
- ✅ Retrieves relevant evidence from your document knowledge base
- ✅ Generates responses that are 100% grounded in retrieved evidence
- ✅ Provides confidence scores and citations for every claim
- ✅ Refuses to guess or hallucinate
- ✅ Ensures complete traceability: claim → citation → chunk → document

---

## 🏗️ Architecture

### System Components

```
┌─────────────────────────────────────────────────────────────┐
│                    Streamlit Frontend                        │
│  (Query Interface, Document Upload, Document Management)   │
└──────────────────────┬──────────────────────────────────────┘
                       │ HTTP/REST API
┌──────────────────────▼──────────────────────────────────────┐
│                    FastAPI Backend                          │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐    │
│  │  Ingestion   │  │  Retrieval   │  │ Intelligence │    │
│  │   Service    │  │   Service    │  │   Service    │    │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘    │
└─────────┼─────────────────┼──────────────────┼─────────────┘
          │                 │                  │
          ▼                 ▼                  ▼
    ┌──────────┐      ┌──────────┐      ┌──────────┐
    │ Document │      │  Qdrant  │      │ Anthropic │
    │ Storage  │      │  Vector  │      │  Claude   │
    │          │      │    DB    │      │    API    │
    └──────────┘      └──────────┘      └──────────┘
```

### Technology Stack

- **Backend Framework**: FastAPI (Python)
- **Frontend**: Streamlit
- **Vector Database**: Qdrant (for semantic search)
- **Embeddings**: Groq API (OpenAI-compatible) `text-embedding-3-small` (1536 dimensions)
- **LLM**: Anthropic Claude Sonnet (for response generation)
- **Document Processing**: LangChain

---

## 🔄 Workflow

### 1. Document Ingestion Flow

```
Upload Document
    ↓
Validate File (type, size)
    ↓
Extract Text (PDF/DOCX/HTML/TXT)
    ↓
Chunk Document (500 tokens, 50 overlap)
    ↓
Generate Embeddings (Groq API)
    ↓
Store in Qdrant Vector DB
    ↓
Status: INDEXED
```

### 2. Query Processing Flow

```
User Query
    ↓
Generate Query Embedding
    ↓
Semantic Search (Qdrant) → Top 20 results
    ↓
Metadata Filtering (domain, date, risk)
    ↓
Re-ranking (optional)
    ↓
Select Top 5-10 Sources
    ↓
Calculate Confidence Score
    ↓
If Confidence ≥ Threshold:
    ↓
Generate Response (Claude) with Evidence
    ↓
Extract Citations
    ↓
Return Response with Citations
```

---

## 📥 Required Inputs

### 1. Document Upload (`POST /api/documents`)

**Endpoint**: `http://localhost:8000/api/documents`

**Method**: `POST`

**Content-Type**: `multipart/form-data`

**Required Input:**
- **File**: Document file (PDF, DOCX, HTML, or TXT)
  - Maximum size: 50 MB
  - Allowed extensions: `.pdf`, `.docx`, `.html`, `.txt`, `.htm`
  - File must have a valid filename

**Optional Input (Metadata):**
- `author`: Document author name (string)
- `source`: Document source name (string)
- `date_published`: Publication date (ISO 8601 datetime string)
- `domain`: One of `"Legal"`, `"Finance"`, `"Operations"`, `"Compliance"` (string)
- `risk_categories`: List of risk category strings (e.g., `["Data Privacy", "Regulatory Compliance"]`)
- `custom_tags`: List of custom tag strings (e.g., `["EU", "Regulation"]`)

**Example Request (cURL):**
```bash
curl -X POST "http://localhost:8000/api/documents" \
  -F "file=@document.pdf" \
  -F 'metadata={"author": "John Doe", "domain": "Legal"}'
```

**Example Request (Python):**
```python
import requests

files = {"file": ("document.pdf", open("document.pdf", "rb"), "application/pdf")}
response = requests.post("http://localhost:8000/api/documents", files=files)
```

---

### 2. Query Documents (`POST /api/query`)

**Endpoint**: `http://localhost:8000/api/query`

**Method**: `POST`

**Content-Type**: `application/json`

**Required Input:**
- `query` (string, 1-1000 characters): Your question about the documents
  - Example: `"What are GDPR data retention requirements?"`

**Optional Input (Filters):**
- `filters.date_range`: Tuple of datetime objects `[start_date, end_date]`
  - Example: `["2020-01-01T00:00:00Z", "2024-12-31T23:59:59Z"]`
- `filters.domain`: List of domains (array of strings)
  - Allowed values: `"Legal"`, `"Finance"`, `"Operations"`, `"Compliance"`
  - Example: `["Legal", "Compliance"]`
- `filters.risk_category`: List of risk categories (array of strings)
  - Example: `["Data Privacy", "Regulatory Compliance"]`
- `filters.confidence_threshold`: Float between 0.0 and 1.0 (default: 0.7)
  - Minimum confidence score required to return a response

**Optional Input (Options):**
- `options.max_sources`: Integer between 1 and 20 (default: 5)
  - Maximum number of source documents to use in response
- `options.include_reasoning`: Boolean (default: false)
  - Whether to include reasoning trace in response

**Example Request:**
```json
{
  "query": "What are GDPR data retention requirements?",
  "filters": {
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

**Example Request (cURL):**
```bash
curl -X POST "http://localhost:8000/api/query" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What are GDPR requirements?",
    "filters": {
      "domain": ["Legal"],
      "confidence_threshold": 0.7
    }
  }'
```

---

### 3. List Documents (`GET /api/documents`)

**Endpoint**: `http://localhost:8000/api/documents`

**Method**: `GET`

**Optional Query Parameters:**
- `limit`: Integer (default: 50, max: 100) - Maximum number of documents to return
- `offset`: Integer (default: 0) - Number of documents to skip

**Example Request:**
```bash
curl "http://localhost:8000/api/documents?limit=10&offset=0"
```

---

### 4. Health Check (`GET /health`)

**Endpoint**: `http://localhost:8000/health`

**Method**: `GET`

**No input required** - Returns service status

---

## 📤 Expected Outputs

### 1. Document Upload Response

**Success Response (201 Created):**
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "title": "GDPR_Official_Text.pdf",
  "file_type": "pdf",
  "status": "pending",
  "uploaded_at": "2025-01-08T12:00:00Z",
  "indexed_at": null,
  "metadata": {
    "author": "European Commission",
    "source": "GDPR Official Text",
    "date_published": null,
    "domain": "Legal",
    "risk_categories": [],
    "custom_tags": [],
    "page_count": null,
    "word_count": null
  }
}
```

**Error Response (422 Unprocessable Entity):**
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

**Error Response (413 Payload Too Large):**
```json
{
  "detail": {
    "error": "VALIDATION_ERROR",
    "message": "File size (75.5 MB) exceeds maximum allowed size of 50 MB",
    "details": {
      "field": "file"
    }
  }
}
```

---

### 2. Query Response

**Success Response (200 OK):**
```json
{
  "query_id": "660e8400-e29b-41d4-a716-446655440000",
  "query_echo": "What are GDPR data retention requirements?",
  "confidence_score": 0.87,
  "summary": "Based on evidence, GDPR requires that personal data be retained only for as long as necessary for the purposes for which it was collected [1]. Organizations must define retention periods based on legal, regulatory, and business requirements [2][3].",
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
      "chunk_id": "550e8400-e29b-41d4-a716-446655440000_chunk_0",
      "excerpt": "Article 5 of the GDPR states that personal data shall be processed lawfully, fairly and in a transparent manner...",
      "page_number": 1,
      "confidence_score": 0.95,
      "retrieved_at": "2025-01-08T12:05:00Z",
      "metadata": {
        "author": "European Commission",
        "source": "GDPR Official Text",
        "date_published": "2016-04-27T00:00:00Z",
        "domain": "Legal",
        "risk_categories": ["Data Privacy", "Regulatory Compliance"],
        "custom_tags": ["EU", "Regulation"]
      }
    },
    {
      "id": "cit_2",
      "document_id": "550e8400-e29b-41d4-a716-446655440000",
      "document_title": "GDPR Official Text",
      "chunk_id": "550e8400-e29b-41d4-a716-446655440000_chunk_5",
      "excerpt": "Organizations must establish clear retention policies that specify how long personal data will be stored...",
      "page_number": 3,
      "confidence_score": 0.88,
      "retrieved_at": "2025-01-08T12:05:00Z",
      "metadata": {
        "author": "European Commission",
        "source": "GDPR Official Text",
        "domain": "Legal"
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

**Error Response - Insufficient Evidence (400 Bad Request):**
```json
{
  "detail": {
    "error": "INSUFFICIENT_EVIDENCE",
    "message": "Not enough relevant evidence found for this query. Try rephrasing or adjusting filters.",
    "details": {
      "confidence": 0.45,
      "sources_retrieved": 2
    }
  }
}
```

**Error Response - Service Unavailable (503 Service Unavailable):**
```json
{
  "detail": {
    "error": "SERVICE_UNAVAILABLE",
    "message": "Retrieval service is not initialized",
    "details": {
      "service": "retrieval"
    }
  }
}
```

---

### 3. List Documents Response

**Success Response (200 OK):**
```json
[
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
      "domain": "Legal",
      "risk_categories": ["Data Privacy", "Regulatory Compliance"]
    }
  },
  {
    "id": "660e8400-e29b-41d4-a716-446655440001",
    "title": "Company Policy Document",
    "file_type": "docx",
    "status": "pending",
    "uploaded_at": "2025-01-08T12:10:00Z",
    "indexed_at": null,
    "metadata": {
      "author": "HR Department",
      "domain": "Operations"
    }
  }
]
```

---

### 4. Health Check Response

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

**When Services Not Initialized:**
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

## 🔑 Key Features

### 1. Evidence-Based Responses
- Every claim in the response is backed by citations
- Citations link to specific document chunks
- Full traceability from claim → citation → chunk → document

### 2. Confidence Scoring
Confidence is calculated using:
- **40%** - Mean relevance score of retrieved evidence
- **30%** - Source diversity (number of unique documents)
- **20%** - Source freshness (document age)
- **10%** - Source authority

**Confidence Thresholds:**
- **High** (≥0.9): Response is highly reliable
- **Moderate** (0.7-0.89): Response is reliable but verify if critical
- **Low** (0.5-0.69): Response has limited confidence, verify sources
- **Insufficient** (<0.5): Response rejected, not enough evidence

### 3. Citation Format
- Citations appear inline as `[1]`, `[2]`, `[3]`
- Each citation includes:
  - Document title and ID
  - Chunk ID and excerpt (max 200 chars)
  - Page number (if available)
  - Confidence score
  - Full document metadata

### 4. Risk Indicators
- Automatically extracted from documents
- Categories: Data Privacy, Regulatory Compliance, etc.
- Severity levels: low, medium, high, critical
- Linked to supporting citations

---

## 🎯 Use Cases

1. **Legal Research**: Query legal documents, regulations, contracts
2. **Compliance Checking**: Verify compliance with regulations
3. **Policy Analysis**: Analyze company policies and procedures
4. **Risk Assessment**: Identify and assess risks from documents
5. **Document Q&A**: Ask questions about uploaded documents

---

## 📊 Data Flow Example

### Example: Querying GDPR Documents

**Input Query:**
```json
{
  "query": "What are the data retention requirements under GDPR?",
  "filters": {
    "domain": ["Legal"],
    "confidence_threshold": 0.7
  }
}
```

**Processing Steps:**
1. Query embedding generated (1536-dim vector)
2. Semantic search in Qdrant → 20 relevant chunks found
3. Filtered by domain "Legal" → 15 chunks remain
4. Re-ranked by relevance → Top 5 selected
5. Confidence calculated: 0.87 (high)
6. Response generated by Claude with evidence
7. Citations extracted and validated
8. Response returned with 5 citations

**Output:**
- Summary with inline citations `[1]`, `[2]`, etc.
- 5 citations with excerpts and metadata
- Confidence score: 0.87
- Risk indicators (if any)
- Processing metadata (time, sources used)

---

## 🚀 Current Implementation Status

### ✅ Fully Implemented
- API structure and routing
- Service initialization framework
- Health check endpoints
- Error handling and validation
- Request/response models
- Document upload (basic)
- Frontend UI (Streamlit)

### ⚠️ Partially Implemented (Placeholders)
- **RetrievalService**: Service class exists, needs Qdrant integration
- **IngestionService**: Service class exists, needs document processing
- **IntelligenceService**: Service class exists, needs Anthropic API integration

### 📝 Next Steps
1. Connect Qdrant vector database
2. Implement document processing (chunking, embedding)
3. Connect Anthropic Claude API
4. Implement citation extraction
5. Add document persistence (database)

---

## 🔧 Configuration

### Environment Variables (.env)
```env
# API Keys
GROQ_API_KEYS=your_groq_api_key_here
ANTHROPIC_API_KEY=your_anthropic_key_here

# Qdrant
QDRANT_HOST=localhost
QDRANT_PORT=6333
QDRANT_COLLECTION_NAME=evidentia_documents

# Document Settings
DOCUMENTS_DIR=data/documents
MAX_FILE_SIZE=52428800  # 50 MB
ALLOWED_FILE_TYPES=.pdf,.docx,.html,.txt,.htm

# RAG Settings
DEFAULT_TOP_K=20
DEFAULT_MAX_SOURCES=5
DEFAULT_CONFIDENCE_THRESHOLD=0.7
CHUNK_SIZE=500
CHUNK_OVERLAP=50
```

---

## 📚 API Documentation

Interactive API documentation available at:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

---

## 🎓 Summary

**Evidentia AI** is a sophisticated RAG-based decision support system that ensures all responses are evidence-grounded with full traceability. It's designed for professionals who need reliable, citation-backed answers from their document knowledge base.

**Key Differentiators:**
- ✅ 100% evidence-based (no hallucinations)
- ✅ Full citation traceability
- ✅ Confidence scoring
- ✅ Risk indicator extraction
- ✅ Professional-grade architecture

**Perfect for:**
- Legal professionals
- Compliance officers
- Risk managers
- Policy analysts
- Research teams

