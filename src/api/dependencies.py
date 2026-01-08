"""Dependency injection for FastAPI routes."""

from typing import Optional
from fastapi import Depends, HTTPException, status
from src.core.exceptions import EvidentiaException


# Service interfaces - these will be implemented by actual service classes
# For now, we'll use placeholder types that can be replaced with actual implementations

class IngestionService:
    """Interface for document ingestion service."""
    pass


class RetrievalService:
    """Interface for retrieval service."""
    pass


class IntelligenceService:
    """Interface for intelligence/generation service."""
    pass


# Global service instances (will be initialized in main.py)
_ingestion_service: Optional[IngestionService] = None
_retrieval_service: Optional[RetrievalService] = None
_intelligence_service: Optional[IntelligenceService] = None


def set_services(
    ingestion: IngestionService,
    retrieval: RetrievalService,
    intelligence: IntelligenceService
):
    """Set global service instances."""
    global _ingestion_service, _retrieval_service, _intelligence_service
    _ingestion_service = ingestion
    _retrieval_service = retrieval
    _intelligence_service = intelligence


def get_ingestion_service() -> Optional[IngestionService]:
    """Get ingestion service dependency."""
    return _ingestion_service


def get_retrieval_service() -> Optional[RetrievalService]:
    """Get retrieval service dependency."""
    return _retrieval_service


def get_intelligence_service() -> Optional[IntelligenceService]:
    """Get intelligence service dependency."""
    return _intelligence_service


def handle_evidentia_exception(exc: EvidentiaException) -> HTTPException:
    """Convert EvidentiaException to HTTPException."""
    status_code = status.HTTP_400_BAD_REQUEST
    
    if exc.error_code == "SERVICE_UNAVAILABLE":
        status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    elif exc.error_code == "DOCUMENT_NOT_FOUND":
        status_code = status.HTTP_404_NOT_FOUND
    elif exc.error_code == "VALIDATION_ERROR":
        status_code = status.HTTP_422_UNPROCESSABLE_ENTITY
    
    return HTTPException(
        status_code=status_code,
        detail={
            "error": exc.error_code,
            "message": exc.message,
            "details": exc.details
        }
    )

