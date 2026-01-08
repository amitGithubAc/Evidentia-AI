"""Custom exceptions for Evidentia AI."""

from typing import Optional, Dict, Any


class EvidentiaException(Exception):
    """Base exception for Evidentia AI."""
    
    def __init__(
        self,
        error_code: str,
        message: str,
        details: Optional[Dict[str, Any]] = None
    ):
        self.error_code = error_code
        self.message = message
        self.details = details or {}
        super().__init__(self.message)


class InsufficientEvidenceError(EvidentiaException):
    """Raised when there is insufficient evidence to answer a query."""
    
    def __init__(
        self,
        message: str = "Not enough relevant evidence found for this query. Try rephrasing or adjusting filters.",
        confidence: Optional[float] = None,
        sources_retrieved: Optional[int] = None
    ):
        details = {}
        if confidence is not None:
            details["confidence"] = confidence
        if sources_retrieved is not None:
            details["sources_retrieved"] = sources_retrieved
        
        super().__init__(
            error_code="INSUFFICIENT_EVIDENCE",
            message=message,
            details=details
        )


class ServiceUnavailableError(EvidentiaException):
    """Raised when a required service is unavailable."""
    
    def __init__(
        self,
        service: str,
        message: Optional[str] = None
    ):
        msg = message or f"Service '{service}' is currently unavailable. Please try again later."
        super().__init__(
            error_code="SERVICE_UNAVAILABLE",
            message=msg,
            details={"service": service}
        )


class LLMGenerationError(EvidentiaException):
    """Raised when LLM generation fails."""
    
    def __init__(
        self,
        message: str = "Failed to generate response from LLM.",
        details: Optional[Dict[str, Any]] = None
    ):
        super().__init__(
            error_code="LLM_GENERATION_ERROR",
            message=message,
            details=details or {}
        )


class ValidationError(EvidentiaException):
    """Raised when request validation fails."""
    
    def __init__(
        self,
        message: str,
        field: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        det = details or {}
        if field:
            det["field"] = field
        super().__init__(
            error_code="VALIDATION_ERROR",
            message=message,
            details=det
        )


class DocumentNotFoundError(EvidentiaException):
    """Raised when a document is not found."""
    
    def __init__(self, document_id: str):
        super().__init__(
            error_code="DOCUMENT_NOT_FOUND",
            message=f"Document with ID '{document_id}' not found.",
            details={"document_id": document_id}
        )


class DocumentProcessingError(EvidentiaException):
    """Raised when document processing fails."""
    
    def __init__(
        self,
        document_id: str,
        message: str = "Failed to process document.",
        details: Optional[Dict[str, Any]] = None
    ):
        det = details or {}
        det["document_id"] = document_id
        super().__init__(
            error_code="DOCUMENT_PROCESSING_ERROR",
            message=message,
            details=det
        )

