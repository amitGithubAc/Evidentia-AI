# data-model.md - Canonical Schemas

**Status**: ACTIVE | **Version**: 1.0 | **Last Updated**: 2025-01-06  
**Purpose**: Canonical Pydantic models and API schemas for Evidentia AI.

**Related Documents**:
- [`claude.md`](claude.md) - AI Constitution (schema violation rules)
- [`rag-architecture.md`](rag-architecture.md) - RAG rules (chunking, citations)
- [`PROMPT_BACKEND.md`](PROMPT_BACKEND.md) - Backend implementation (model usage)
- [`evaluation.md`](evaluation.md) - Evaluation metrics (schema validation)

---

## OVERVIEW

This document defines all **Pydantic models** and **API schemas** used in Evidentia AI. All code must use these exact schemas—no deviations allowed without updating this document first.

**Consult this document** when implementing models, API routes, or data validation.

---

## CORE MODELS

### Document Model

```python
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List
from enum import Enum

class DocumentStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    INDEXED = "indexed"
    FAILED = "failed"

class DocumentMetadata(BaseModel):
    """Metadata for a document."""
    author: Optional[str] = Field(None, description="Document author")
    source: Optional[str] = Field(None, description="Document source (e.g., 'GDPR Official Text')")
    date_published: Optional[datetime] = Field(None, description="Publication date")
    domain: Optional[str] = Field(None, description="Domain (Legal, Finance, Operations, Compliance)")
    risk_categories: List[str] = Field(default_factory=list, description="Risk categories")
    custom_tags: List[str] = Field(default_factory=list, description="Custom tags")
    page_count: Optional[int] = Field(None, description="Number of pages")
    word_count: Optional[int] = Field(None, description="Number of words")

class Document(BaseModel):
    """Document model."""
    id: str = Field(..., description="Unique document identifier (UUID)")
    title: str = Field(..., description="Document title")
    file_path: str = Field(..., description="Path to original file")
    file_type: str = Field(..., description="File type (pdf, docx, html, txt)")
    file_hash: str = Field(..., description="SHA256 hash for deduplication")
    status: DocumentStatus = Field(default=DocumentStatus.PENDING, description="Processing status")
    uploaded_at: datetime = Field(default_factory=datetime.utcnow, description="Upload timestamp")
    indexed_at: Optional[datetime] = Field(None, description="Indexing timestamp")
    metadata: DocumentMetadata = Field(..., description="Document metadata")
```

**Example JSON**:
```json
{
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "title": "GDPR Official Text",
    "file_path": "data/documents/gdpr.pdf",
    "file_type": "pdf",
    "file_hash": "a3b5c7d9e1f2g3h4i5j6k7l8m9n0o1p2q3r4s5t6u7v8w9x0y1z2",
    "status": "indexed",
    "uploaded_at": "2025-01-06T10:00:00Z",
    "indexed_at": "2025-01-06T10:00:05Z",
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

### Chunk Model

```python
class ChunkMetadata(BaseModel):
    """Metadata for a chunk."""
    chunk_index: int = Field(..., description="Position in document (0-based)")
    char_start: int = Field(..., description="Character start position")
    char_end: int = Field(..., description="Character end position")
    page_number: Optional[int] = Field(None, description="Page number")
    section_title: Optional[str] = Field(None, description="Section title")
    previous_chunk_id: Optional[str] = Field(None, description="Previous chunk ID")
    next_chunk_id: Optional[str] = Field(None, description="Next chunk ID")

class Chunk(BaseModel):
    """Chunk model."""
    id: str = Field(..., description="Unique chunk identifier")
    document_id: str = Field(..., description="Parent document ID")
    text: str = Field(..., description="Chunk text content")
    embedding: Optional[List[float]] = Field(None, description="Embedding vector (1536-dim)")
    metadata: ChunkMetadata = Field(..., description="Chunk metadata")
```

**Example JSON**:
```json
{
    "id": "550e8400-e29b-41d4-a716-446655440000_chunk_0",
    "document_id": "550e8400-e29b-41d4-a716-446655440000",
    "text": "Article 5 of the GDPR states that personal data shall be processed lawfully, fairly and in a transparent manner...",
    "embedding": [0.123, -0.456, 0.789, ...],
    "metadata": {
        "chunk_index": 0,
        "char_start": 0,
        "char_end": 500,
        "page_number": 1,
        "section_title": "Article 5",
        "previous_chunk_id": null,
        "next_chunk_id": "550e8400-e29b-41d4-a716-446655440000_chunk_1"
    }
}
```

### Evidence Model

```python
class Evidence(BaseModel):
    """Evidence model (retrieved chunk with relevance score)."""
    chunk: Chunk = Field(..., description="Retrieved chunk")
    relevance_score: float = Field(..., ge=0.0, le=1.0, description="Relevance score (0.0-1.0)")
    document_metadata: DocumentMetadata = Field(..., description="Document metadata")
    retrieved_at: datetime = Field(default_factory=datetime.utcnow, description="Retrieval timestamp")
```

**Example JSON**:
```json
{
    "chunk": {
        "id": "550e8400-e29b-41d4-a716-446655440000_chunk_0",
        "document_id": "550e8400-e29b-41d4-a716-446655440000",
        "text": "Article 5 of the GDPR states...",
        "embedding": null,
        "metadata": {
            "chunk_index": 0,
            "char_start": 0,
            "char_end": 500,
            "page_number": 1,
            "section_title": "Article 5",
            "previous_chunk_id": null,
            "next_chunk_id": "550e8400-e29b-41d4-a716-446655440000_chunk_1"
        }
    },
    "relevance_score": 0.95,
    "document_metadata": {
        "author": "European Commission",
        "source": "GDPR Official Text",
        "date_published": "2016-04-27T00:00:00Z",
        "domain": "Legal",
        "risk_categories": ["Data Privacy", "Regulatory Compliance"],
        "custom_tags": ["EU", "Regulation"],
        "page_count": 88,
        "word_count": 55000
    },
    "retrieved_at": "2025-01-06T10:05:00Z"
}
```

### Citation Model

```python
class Citation(BaseModel):
    """Citation model."""
    id: str = Field(..., description="Citation identifier (e.g., 'cit_1', 'cit_2')")
    document_id: str = Field(..., description="Source document ID")
    document_title: str = Field(..., description="Source document title")
    chunk_id: str = Field(..., description="Source chunk ID")
    excerpt: str = Field(..., max_length=200, description="Excerpt from source (max 200 chars)")
    page_number: Optional[int] = Field(None, description="Page number")
    confidence_score: float = Field(..., ge=0.0, le=1.0, description="Confidence score (0.0-1.0)")
    retrieved_at: datetime = Field(..., description="Retrieval timestamp")
    metadata: DocumentMetadata = Field(..., description="Document metadata")
```

**Example JSON**:
```json
{
    "id": "cit_1",
    "document_id": "550e8400-e29b-41d4-a716-446655440000",
    "document_title": "GDPR Official Text",
    "chunk_id": "550e8400-e29b-41d4-a716-446655440000_chunk_0",
    "excerpt": "Article 5 of the GDPR states that personal data shall be processed lawfully, fairly and in a transparent manner...",
    "page_number": 1,
    "confidence_score": 0.95,
    "retrieved_at": "2025-01-06T10:05:00Z",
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

### Risk Indicator Model

```python
from typing import Literal

class RiskIndicator(BaseModel):
    """Risk indicator model."""
    category: str = Field(..., description="Risk category (e.g., 'Data Privacy', 'Regulatory Compliance')")
    severity: Literal["low", "medium", "high", "critical"] = Field(..., description="Risk severity")
    description: str = Field(..., description="Risk description")
    supporting_citation_ids: List[str] = Field(default_factory=list, description="Supporting citation IDs")
```

**Example JSON**:
```json
{
    "category": "Regulatory Compliance",
    "severity": "high",
    "description": "GDPR requires explicit consent for data processing",
    "supporting_citation_ids": ["cit_1", "cit_2"]
}
```

### Response Metadata Model

```python
class ResponseMetadata(BaseModel):
    """Response metadata model."""
    retrieval_time_ms: int = Field(..., description="Retrieval time in milliseconds")
    generation_time_ms: int = Field(..., description="Generation time in milliseconds")
    sources_retrieved: int = Field(..., description="Number of sources retrieved")
    sources_used: int = Field(..., description="Number of sources used in response")
    model_used: str = Field(..., description="LLM model used (e.g., 'claude-sonnet-4-20250514')")
```

**Example JSON**:
```json
{
    "retrieval_time_ms": 450,
    "generation_time_ms": 1200,
    "sources_retrieved": 20,
    "sources_used": 5,
    "model_used": "claude-sonnet-4-20250514"
}
```

### Query Response Model

```python
class QueryResponse(BaseModel):
    """Query response model."""
    query_id: str = Field(..., description="Query identifier (UUID)")
    query_echo: str = Field(..., description="Echo of original query")
    confidence_score: float = Field(..., ge=0.0, le=1.0, description="Confidence score (0.0-1.0)")
    summary: str = Field(..., description="Response summary (Markdown formatted)")
    risk_indicators: List[RiskIndicator] = Field(default_factory=list, description="Risk indicators")
    citations: List[Citation] = Field(default_factory=list, description="Citations")
    reasoning_trace: Optional[str] = Field(None, description="Reasoning trace (Markdown formatted)")
    metadata: ResponseMetadata = Field(..., description="Response metadata")
```

**Example JSON**:
```json
{
    "query_id": "660e8400-e29b-41d4-a716-446655440000",
    "query_echo": "What are the GDPR data retention requirements?",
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
            "retrieved_at": "2025-01-06T10:05:00Z",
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

---

## API SCHEMAS

### Query Request Schema

```python
class QueryFilters(BaseModel):
    """Query filters."""
    date_range: Optional[tuple[datetime, datetime]] = Field(None, description="Date range filter")
    domain: Optional[List[str]] = Field(None, description="Domain filter (Legal, Finance, Operations, Compliance)")
    risk_category: Optional[List[str]] = Field(None, description="Risk category filter")
    confidence_threshold: float = Field(0.7, ge=0.0, le=1.0, description="Minimum confidence threshold")

class QueryOptions(BaseModel):
    """Query options."""
    max_sources: int = Field(5, ge=1, le=20, description="Maximum number of sources")
    include_reasoning: bool = Field(False, description="Include reasoning trace")

class QueryRequest(BaseModel):
    """Query request schema."""
    query: str = Field(..., min_length=1, max_length=1000, description="Query string")
    filters: Optional[QueryFilters] = Field(None, description="Query filters")
    options: Optional[QueryOptions] = Field(None, description="Query options")
```

**Example JSON**:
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

### Document Upload Request Schema

```python
class DocumentUploadRequest(BaseModel):
    """Document upload request schema."""
    file: bytes = Field(..., description="File content")
    filename: str = Field(..., description="File name")
    metadata: Optional[DocumentMetadata] = Field(None, description="Optional document metadata")
```

**Note**: In FastAPI, file uploads are handled via `UploadFile`, not Pydantic model. This schema is for reference.

### Document Response Schema

```python
class DocumentResponse(BaseModel):
    """Document response schema."""
    id: str
    title: str
    file_type: str
    status: DocumentStatus
    uploaded_at: datetime
    indexed_at: Optional[datetime]
    metadata: DocumentMetadata
```

**Example JSON**:
```json
{
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "title": "GDPR Official Text",
    "file_type": "pdf",
    "status": "indexed",
    "uploaded_at": "2025-01-06T10:00:00Z",
    "indexed_at": "2025-01-06T10:00:05Z",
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

### Error Response Schema

```python
class ErrorResponse(BaseModel):
    """Error response schema."""
    error: str = Field(..., description="Error code")
    message: str = Field(..., description="Error message")
    details: Optional[Dict[str, Any]] = Field(None, description="Additional error details")
```

**Example JSON**:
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

---

## VALIDATION RULES

### Field Constraints

- **UUIDs**: Must be valid UUID v4 format
- **Timestamps**: Must be ISO 8601 format (UTC)
- **Confidence Scores**: Must be between 0.0 and 1.0 (inclusive)
- **Relevance Scores**: Must be between 0.0 and 1.0 (inclusive)
- **Query Strings**: Must be between 1 and 1000 characters
- **Excerpts**: Must be maximum 200 characters
- **File Types**: Must be one of: `pdf`, `docx`, `html`, `txt`
- **Document Status**: Must be one of: `pending`, `processing`, `indexed`, `failed`
- **Risk Severity**: Must be one of: `low`, `medium`, `high`, `critical`
- **Domain**: Must be one of: `Legal`, `Finance`, `Operations`, `Compliance`

### Required Fields

- **Document**: `id`, `title`, `file_path`, `file_type`, `file_hash`, `metadata`
- **Chunk**: `id`, `document_id`, `text`, `metadata`
- **Evidence**: `chunk`, `relevance_score`, `document_metadata`
- **Citation**: `id`, `document_id`, `document_title`, `chunk_id`, `excerpt`, `confidence_score`, `retrieved_at`, `metadata`
- **QueryResponse**: `query_id`, `query_echo`, `confidence_score`, `summary`, `citations`, `metadata`

### Optional Fields

- **Document**: `indexed_at`
- **Chunk**: `embedding`, `metadata.page_number`, `metadata.section_title`, `metadata.previous_chunk_id`, `metadata.next_chunk_id`
- **DocumentMetadata**: All fields optional
- **QueryResponse**: `risk_indicators`, `reasoning_trace`

---

## ENUMS

### DocumentStatus Enum

```python
class DocumentStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    INDEXED = "indexed"
    FAILED = "failed"
```

### RiskSeverity Enum

```python
class RiskSeverity(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"
```

### Domain Enum

```python
class Domain(str, Enum):
    LEGAL = "Legal"
    FINANCE = "Finance"
    OPERATIONS = "Operations"
    COMPLIANCE = "Compliance"
```

---

## MIGRATION RULES

### Adding Fields

1. **MUST** add field as optional first (backward compatible)
2. **MUST** update this document
3. **MUST** update all code that uses the model
4. **MUST** add migration script if database schema changes

### Removing Fields

1. **MUST** mark field as deprecated first
2. **MUST** wait one release cycle
3. **MUST** update this document
4. **MUST** update all code that uses the model

### Changing Field Types

1. **MUST** create migration plan
2. **MUST** update this document
3. **MUST** update all code that uses the model
4. **MUST** test migration thoroughly

---

## CONCLUSION

This document defines all **Pydantic models** and **API schemas** for Evidentia AI. All code must use these exact schemas—no deviations allowed without updating this document first.

**Remember**: Consistency is key. All models must match these schemas exactly.

---

**End of data-model.md**

