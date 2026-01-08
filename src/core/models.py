"""Core Pydantic models for Evidentia AI.

All models must match the schemas defined in data-model.md exactly.
"""

from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List, Dict, Any, Literal
from enum import Enum
import uuid


# ============================================================================
# ENUMS
# ============================================================================

class DocumentStatus(str, Enum):
    """Document processing status."""
    PENDING = "pending"
    PROCESSING = "processing"
    INDEXED = "indexed"
    FAILED = "failed"


class RiskSeverity(str, Enum):
    """Risk severity levels."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class Domain(str, Enum):
    """Document domain categories."""
    LEGAL = "Legal"
    FINANCE = "Finance"
    OPERATIONS = "Operations"
    COMPLIANCE = "Compliance"


# ============================================================================
# METADATA MODELS
# ============================================================================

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


class ChunkMetadata(BaseModel):
    """Metadata for a chunk."""
    chunk_index: int = Field(..., description="Position in document (0-based)")
    char_start: int = Field(..., description="Character start position")
    char_end: int = Field(..., description="Character end position")
    page_number: Optional[int] = Field(None, description="Page number")
    section_title: Optional[str] = Field(None, description="Section title")
    previous_chunk_id: Optional[str] = Field(None, description="Previous chunk ID")
    next_chunk_id: Optional[str] = Field(None, description="Next chunk ID")


# ============================================================================
# CORE ENTITY MODELS
# ============================================================================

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


class Chunk(BaseModel):
    """Chunk model."""
    id: str = Field(..., description="Unique chunk identifier")
    document_id: str = Field(..., description="Parent document ID")
    text: str = Field(..., description="Chunk text content")
    embedding: Optional[List[float]] = Field(None, description="Embedding vector (1536-dim)")
    metadata: ChunkMetadata = Field(..., description="Chunk metadata")


class Evidence(BaseModel):
    """Evidence model (retrieved chunk with relevance score)."""
    chunk: Chunk = Field(..., description="Retrieved chunk")
    relevance_score: float = Field(..., ge=0.0, le=1.0, description="Relevance score (0.0-1.0)")
    document_metadata: DocumentMetadata = Field(..., description="Document metadata")
    retrieved_at: datetime = Field(default_factory=datetime.utcnow, description="Retrieval timestamp")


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


class RiskIndicator(BaseModel):
    """Risk indicator model."""
    category: str = Field(..., description="Risk category (e.g., 'Data Privacy', 'Regulatory Compliance')")
    severity: Literal["low", "medium", "high", "critical"] = Field(..., description="Risk severity")
    description: str = Field(..., description="Risk description")
    supporting_citation_ids: List[str] = Field(default_factory=list, description="Supporting citation IDs")


class ResponseMetadata(BaseModel):
    """Response metadata model."""
    retrieval_time_ms: int = Field(..., description="Retrieval time in milliseconds")
    generation_time_ms: int = Field(..., description="Generation time in milliseconds")
    sources_retrieved: int = Field(..., description="Number of sources retrieved")
    sources_used: int = Field(..., description="Number of sources used in response")
    model_used: str = Field(..., description="LLM model used (e.g., 'claude-sonnet-4-20250514')")


# ============================================================================
# API REQUEST/RESPONSE MODELS
# ============================================================================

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


class DocumentResponse(BaseModel):
    """Document response schema."""
    id: str
    title: str
    file_type: str
    status: DocumentStatus
    uploaded_at: datetime
    indexed_at: Optional[datetime]
    metadata: DocumentMetadata


class ErrorResponse(BaseModel):
    """Error response schema."""
    error: str = Field(..., description="Error code")
    message: str = Field(..., description="Error message")
    details: Optional[Dict[str, Any]] = Field(None, description="Additional error details")


class HealthResponse(BaseModel):
    """Health check response."""
    status: str = Field(..., description="Service status")
    version: str = Field(..., description="API version")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Current timestamp")
    services: Dict[str, str] = Field(default_factory=dict, description="Service statuses")

