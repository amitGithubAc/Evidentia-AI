"""Document management endpoints."""

import logging
import hashlib
import uuid
from datetime import datetime
from pathlib import Path
from typing import List
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, status
from fastapi.responses import FileResponse
from src.core.models import (
    Document,
    DocumentResponse,
    DocumentStatus,
    DocumentMetadata
)
from src.core.exceptions import (
    DocumentNotFoundError,
    DocumentProcessingError,
    ValidationError
)
from src.api.dependencies import get_ingestion_service
from src.api.config import settings

logger = logging.getLogger(__name__)

router = APIRouter()

# Allowed file types (from settings)
ALLOWED_EXTENSIONS = set(settings.allowed_file_types)
MAX_FILE_SIZE = settings.max_file_size


def validate_file(file: UploadFile) -> None:
    """Validate uploaded file."""
    # Check file extension
    file_ext = Path(file.filename).suffix.lower()
    if file_ext not in ALLOWED_EXTENSIONS:
        raise ValidationError(
            message=f"File type '{file_ext}' not allowed. Allowed types: {', '.join(ALLOWED_EXTENSIONS)}",
            field="file"
        )
    
    # Check content type
    if file.content_type and not any(
        ext in file.content_type for ext in ["pdf", "document", "html", "text", "plain"]
    ):
        logger.warning(f"Unexpected content type: {file.content_type} for file: {file.filename}")


def calculate_file_hash(content: bytes) -> str:
    """Calculate SHA256 hash of file content."""
    return hashlib.sha256(content).hexdigest()


@router.post("/documents", response_model=DocumentResponse, status_code=status.HTTP_201_CREATED)
async def upload_document(
    file: UploadFile = File(...),
    ingestion_service = Depends(get_ingestion_service)
):
    """Upload and index a document."""
    # Note: ingestion_service can be None - basic upload still works without full service
    """
    Upload and index a document.
    
    Supported formats: PDF, DOCX, HTML, TXT
    Maximum file size: 50 MB
    """
    logger.info(f"Uploading document: {file.filename}")
    
    try:
        # Validate file
        validate_file(file)
        
        # Read file content
        content = await file.read()
        
        # Check file size
        if len(content) > MAX_FILE_SIZE:
            raise ValidationError(
                message=f"File size exceeds maximum allowed size of {MAX_FILE_SIZE / (1024*1024):.0f} MB",
                field="file"
            )
        
        # Calculate file hash
        file_hash = calculate_file_hash(content)
        
        # Determine file type
        file_ext = Path(file.filename).suffix.lower()
        file_type = file_ext.lstrip(".")
        
        # Save file to documents directory
        documents_dir = Path(settings.documents_dir)
        documents_dir.mkdir(parents=True, exist_ok=True)
        
        # Generate document ID
        document_id = str(uuid.uuid4())
        file_path = documents_dir / f"{document_id}{file_ext}"
        
        # Write file
        with open(file_path, "wb") as f:
            f.write(content)
        
        # Create document metadata
        metadata = DocumentMetadata(
            source=file.filename,
            custom_tags=[]
        )
        
        # Create document
        document = Document(
            id=document_id,
            title=file.filename,
            file_path=str(file_path),
            file_type=file_type,
            file_hash=file_hash,
            status=DocumentStatus.PENDING,
            uploaded_at=datetime.utcnow(),
            metadata=metadata
        )
        
        # TODO: Process document asynchronously
        # This should trigger document processing in the background
        # await ingestion_service.process_document(document)
        
        logger.info(f"Document uploaded: {document_id}")
        
        return DocumentResponse(
            id=document.id,
            title=document.title,
            file_type=document.file_type,
            status=document.status,
            uploaded_at=document.uploaded_at,
            indexed_at=document.indexed_at,
            metadata=document.metadata
        )
        
    except ValidationError as e:
        logger.warning(f"Document upload validation failed: {e.message}")
        raise
    
    except Exception as e:
        logger.error(f"Document upload failed: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "error": "UPLOAD_ERROR",
                "message": "Failed to upload document.",
                "details": {}
            }
        )


@router.get("/documents", response_model=List[DocumentResponse])
async def list_documents(
    limit: int = 50,
    offset: int = 0,
    ingestion_service = Depends(get_ingestion_service)
):
    """List all documents."""
    # Note: ingestion_service can be None - returns empty list if service not available
    """
    List all documents.
    
    Parameters:
    - limit: Maximum number of documents to return (default: 50, max: 100)
    - offset: Number of documents to skip (default: 0)
    """
    if limit > 100:
        limit = 100
    if limit < 1:
        limit = 50
    if offset < 0:
        offset = 0
    
    # TODO: Implement actual document listing from service
    # documents = await ingestion_service.list_documents(limit=limit, offset=offset)
    
    # Placeholder: Return empty list
    documents = []
    
    return [
        DocumentResponse(
            id=doc.id,
            title=doc.title,
            file_type=doc.file_type,
            status=doc.status,
            uploaded_at=doc.uploaded_at,
            indexed_at=doc.indexed_at,
            metadata=doc.metadata
        )
        for doc in documents
    ]


@router.get("/documents/{document_id}", response_model=DocumentResponse)
async def get_document(
    document_id: str,
    ingestion_service = Depends(get_ingestion_service)
):
    """Get a specific document by ID."""
    # Note: ingestion_service can be None - will raise DocumentNotFoundError
    """Get a specific document by ID."""
    # TODO: Implement actual document retrieval from service
    # document = await ingestion_service.get_document(document_id)
    # if not document:
    #     raise DocumentNotFoundError(document_id)
    
    # Placeholder: Raise not found
    raise DocumentNotFoundError(document_id)


@router.delete("/documents/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_document(
    document_id: str,
    ingestion_service = Depends(get_ingestion_service)
):
    """Delete a document by ID."""
    # Note: ingestion_service can be None - will raise DocumentNotFoundError
    """Delete a document by ID."""
    # TODO: Implement actual document deletion from service
    # document = await ingestion_service.get_document(document_id)
    # if not document:
    #     raise DocumentNotFoundError(document_id)
    # 
    # await ingestion_service.delete_document(document_id)
    
    # Placeholder: Raise not found
    raise DocumentNotFoundError(document_id)


@router.get("/documents/{document_id}/download")
async def download_document(
    document_id: str,
    ingestion_service = Depends(get_ingestion_service)
):
    """Download the original document file."""
    # TODO: Implement actual document download
    # document = await ingestion_service.get_document(document_id)
    # if not document:
    #     raise DocumentNotFoundError(document_id)
    # 
    # file_path = Path(document.file_path)
    # if not file_path.exists():
    #     raise DocumentNotFoundError(document_id)
    # 
    # return FileResponse(
    #     path=file_path,
    #     filename=document.title,
    #     media_type="application/octet-stream"
    # )
    
    # Placeholder: Raise not found
    raise DocumentNotFoundError(document_id)

