# Evidentia AI API Documentation

## Overview

The Evidentia AI API is a RESTful API built with FastAPI that provides endpoints for:
- Document upload and management
- RAG-based query processing
- Health monitoring

## Quick Start

### Running the API

```bash
# Using uvicorn directly
uvicorn src.api.main:app --reload --host 0.0.0.0 --port 8000

# Using poetry (as specified in main README)
poetry run uvicorn src.api.main:app --reload
```

The API will be available at:
- API: http://localhost:8000
- Documentation: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## API Endpoints

### Health Check

#### `GET /health`
Check API health status.

**Response:**
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "timestamp": "2025-01-06T10:00:00Z",
  "services": {
    "retrieval": "available",
    "ingestion": "available",
    "intelligence": "available"
  }
}
```

#### `GET /health/live`
Liveness probe for container orchestration.

#### `GET /health/ready`
Readiness probe for container orchestration.

### Document Management

#### `POST /api/documents`
Upload a document for indexing.

**Request:**
- Content-Type: `multipart/form-data`
- Body: File upload (PDF, DOCX, HTML, TXT)
- Max file size: 50 MB

**Response:**
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "title": "document.pdf",
  "file_type": "pdf",
  "status": "pending",
  "uploaded_at": "2025-01-06T10:00:00Z",
  "indexed_at": null,
  "metadata": {
    "author": null,
    "source": "document.pdf",
    "date_published": null,
    "domain": null,
    "risk_categories": [],
    "custom_tags": [],
    "page_count": null,
    "word_count": null
  }
}
```

#### `GET /api/documents`
List all documents.

**Query Parameters:**
- `limit` (int, default: 50, max: 100): Maximum number of documents
- `offset` (int, default: 0): Number of documents to skip

**Response:**
```json
[
  {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "title": "document.pdf",
    "file_type": "pdf",
    "status": "indexed",
    "uploaded_at": "2025-01-06T10:00:00Z",
    "indexed_at": "2025-01-06T10:00:05Z",
    "metadata": {...}
  }
]
```

#### `GET /api/documents/{document_id}`
Get a specific document by ID.

#### `DELETE /api/documents/{document_id}`
Delete a document by ID.

#### `GET /api/documents/{document_id}/download`
Download the original document file.

### Query Processing

#### `POST /api/query`
Query documents using RAG pipeline.

**Request:**
```json
{
  "query": "What are the GDPR data retention requirements?",
  "filters": {
    "date_range": null,
    "domain": ["Legal"],
    "risk_category": ["Regulatory Compliance"],
    "confidence_threshold": 0.7
  },
  "options": {
    "max_sources": 5,
    "include_reasoning": true
  }
}
```

**Response:**
```json
{
  "query_id": "660e8400-e29b-41d4-a716-446655440000",
  "query_echo": "What are the GDPR data retention requirements?",
  "confidence_score": 0.87,
  "summary": "Based on evidence, GDPR requires that personal data be retained only for as long as necessary...",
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
      "excerpt": "Article 5 of the GDPR states that personal data shall be processed lawfully...",
      "page_number": 1,
      "confidence_score": 0.95,
      "retrieved_at": "2025-01-06T10:05:00Z",
      "metadata": {...}
    }
  ],
  "reasoning_trace": "Retrieved 47 documents → Filtered to 5 → High overlap in GDPR articles → Selected top 5 sources",
  "metadata": {
    "retrieval_time_ms": 450,
    "generation_time_ms": 1200,
    "sources_retrieved": 20,
    "sources_used": 5,
    "model_used": "claude-sonnet-4-20250514"
  }
}
```

## Error Responses

All errors follow this format:

```json
{
  "error": "ERROR_CODE",
  "message": "Human-readable error message",
  "details": {
    "additional": "context"
  }
}
```

### Common Error Codes

- `INSUFFICIENT_EVIDENCE`: Not enough relevant evidence found
- `SERVICE_UNAVAILABLE`: Required service is unavailable
- `LLM_GENERATION_ERROR`: LLM generation failed
- `VALIDATION_ERROR`: Request validation failed
- `DOCUMENT_NOT_FOUND`: Document not found
- `DOCUMENT_PROCESSING_ERROR`: Document processing failed
- `INTERNAL_SERVER_ERROR`: Unexpected server error

## Configuration

Configuration is loaded from environment variables. See `src/api/config.py` for all available settings.

Key environment variables:
- `GROQ_API_KEYS`: Groq API key(s) for embeddings (comma-separated, first one used)
- `ANTHROPIC_API_KEY`: Anthropic API key for LLM
- `QDRANT_HOST`: Qdrant host (default: localhost)
- `QDRANT_PORT`: Qdrant port (default: 6333)
- `DOCUMENTS_DIR`: Documents directory (default: data/documents)

## Architecture

The API follows a clean architecture pattern:

```
src/api/
├── main.py              # FastAPI app and lifecycle
├── config.py            # Configuration
├── dependencies.py      # Dependency injection
├── middleware.py        # Middleware (logging, CORS)
└── routes/
    ├── health.py        # Health check endpoints
    ├── documents.py     # Document management
    └── query.py         # Query processing
```

## Service Integration

The API uses dependency injection for services:

- `IngestionService`: Document processing and indexing
- `RetrievalService`: Semantic search and evidence retrieval
- `IntelligenceService`: LLM generation and response creation

Services are initialized in `main.py` lifespan and injected into routes via FastAPI's dependency system.

## Next Steps

To complete the implementation:

1. **Implement Services**: Create actual implementations for `IngestionService`, `RetrievalService`, and `IntelligenceService`
2. **Connect to Qdrant**: Initialize Qdrant client and implement vector operations
3. **Implement Embeddings**: Connect to Groq API (OpenAI-compatible) for embedding generation
4. **Implement LLM**: Connect to Anthropic Claude for response generation
5. **Add Authentication**: Implement API key or OAuth authentication
6. **Add Rate Limiting**: Implement rate limiting for production use
7. **Add Caching**: Implement response caching for common queries

## Testing

```bash
# Run tests
poetry run pytest

# Test API endpoints
curl http://localhost:8000/health
curl http://localhost:8000/docs
```

## Production Deployment

For production:

1. Set appropriate CORS origins
2. Configure authentication
3. Set up proper logging
4. Configure rate limiting
5. Use a production ASGI server (e.g., gunicorn with uvicorn workers)
6. Set up monitoring and alerting

