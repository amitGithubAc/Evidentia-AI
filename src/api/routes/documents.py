"""Document management endpoints."""

import logging
import hashlib
import uuid
import json
from datetime import datetime
from pathlib import Path
from typing import List, Dict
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

# Allowed file types (from settings) - strip whitespace and ensure lowercase
ALLOWED_EXTENSIONS = {ext.strip().lower() for ext in settings.allowed_file_types}
MAX_FILE_SIZE = settings.max_file_size

# Document storage file (simple JSON-based storage)
DOCUMENTS_STORAGE_FILE = Path(settings.documents_dir) / ".documents.json"


def load_documents() -> Dict[str, Document]:
    """Load documents from storage."""
    if not DOCUMENTS_STORAGE_FILE.exists():
        # Try to recover documents from existing files
        return recover_documents_from_files()
    
    try:
        with open(DOCUMENTS_STORAGE_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
            documents = {}
            for doc_id, doc_data in data.items():
                try:
                    # Handle datetime parsing
                    if doc_data.get('uploaded_at'):
                        doc_data['uploaded_at'] = datetime.fromisoformat(doc_data['uploaded_at'].replace('Z', '+00:00'))
                    if doc_data.get('indexed_at'):
                        doc_data['indexed_at'] = datetime.fromisoformat(doc_data['indexed_at'].replace('Z', '+00:00'))
                    if doc_data.get('metadata', {}).get('date_published'):
                        doc_data['metadata']['date_published'] = datetime.fromisoformat(doc_data['metadata']['date_published'].replace('Z', '+00:00'))
                    
                    # Handle status enum
                    status_str = doc_data.get('status', 'pending')
                    if isinstance(status_str, str):
                        doc_data['status'] = DocumentStatus[status_str.upper()] if status_str.upper() in DocumentStatus.__members__ else DocumentStatus.PENDING
                    
                    documents[doc_id] = Document(**doc_data)
                except Exception as e:
                    logger.warning(f"Failed to parse document {doc_id}: {str(e)}")
                    continue
            return documents
    except Exception as e:
        logger.error(f"Failed to load documents: {str(e)}")
        # Try recovery
        return recover_documents_from_files()


def recover_documents_from_files() -> Dict[str, Document]:
    """Recover documents from existing files in the documents directory."""
    documents = {}
    documents_dir = Path(settings.documents_dir)
    
    if not documents_dir.exists():
        return documents
    
    logger.info("Attempting to recover documents from existing files...")
    
    # Scan for document files
    for file_path in documents_dir.glob("*.*"):
        # Skip the storage file itself
        if file_path.name == ".documents.json":
            continue
        
        try:
            # Extract document ID from filename (format: {uuid}.{ext})
            stem = file_path.stem
            if len(stem) == 36:  # UUID length
                doc_id = stem
                file_ext = file_path.suffix.lower()
                file_type = file_ext.lstrip(".")
                
                # Calculate file hash
                with open(file_path, 'rb') as f:
                    file_content = f.read()
                    file_hash = calculate_file_hash(file_content)
                
                # Create document metadata
                metadata = DocumentMetadata(
                    source=file_path.name,
                    custom_tags=[]
                )
                
                # Create document (status unknown, will be updated on next processing)
                document = Document(
                    id=doc_id,
                    title=file_path.name,
                    file_path=str(file_path),
                    file_type=file_type,
                    file_hash=file_hash,
                    status=DocumentStatus.PENDING,  # Will need to be reprocessed
                    uploaded_at=datetime.fromtimestamp(file_path.stat().st_mtime),
                    metadata=metadata
                )
                
                documents[doc_id] = document
                logger.info(f"Recovered document: {file_path.name}")
        except Exception as e:
            logger.warning(f"Failed to recover document from {file_path}: {str(e)}")
            continue
    
    # Save recovered documents
    if documents:
        logger.info(f"Recovered {len(documents)} document(s), saving to storage...")
        try:
            DOCUMENTS_STORAGE_FILE.parent.mkdir(parents=True, exist_ok=True)
            with open(DOCUMENTS_STORAGE_FILE, 'w', encoding='utf-8') as f:
                json.dump(
                    {
                        doc_id: {
                            "id": doc.id,
                            "title": doc.title,
                            "file_path": doc.file_path,
                            "file_type": doc.file_type,
                            "file_hash": doc.file_hash,
                            "status": doc.status.value if hasattr(doc.status, 'value') else str(doc.status),
                            "uploaded_at": doc.uploaded_at.isoformat() if doc.uploaded_at else None,
                            "indexed_at": doc.indexed_at.isoformat() if doc.indexed_at else None,
                            "metadata": {
                                "author": doc.metadata.author,
                                "source": doc.metadata.source,
                                "date_published": doc.metadata.date_published.isoformat() if doc.metadata.date_published else None,
                                "domain": doc.metadata.domain,
                                "risk_categories": doc.metadata.risk_categories,
                                "custom_tags": doc.metadata.custom_tags,
                                "page_count": doc.metadata.page_count,
                                "word_count": doc.metadata.word_count
                            }
                        }
                        for doc_id, doc in documents.items()
                    },
                    f,
                    indent=2,
                    default=str
                )
        except Exception as e:
            logger.error(f"Failed to save recovered documents: {str(e)}")
    
    return documents


def save_document(document: Document):
    """Save document to storage."""
    documents = load_documents()
    documents[document.id] = document
    
    # Ensure directory exists
    DOCUMENTS_STORAGE_FILE.parent.mkdir(parents=True, exist_ok=True)
    
    try:
        with open(DOCUMENTS_STORAGE_FILE, 'w', encoding='utf-8') as f:
            json.dump(
                {
                    doc_id: {
                        "id": doc.id,
                        "title": doc.title,
                        "file_path": doc.file_path,
                        "file_type": doc.file_type,
                        "file_hash": doc.file_hash,
                        "status": doc.status.value if hasattr(doc.status, 'value') else str(doc.status),
                        "uploaded_at": doc.uploaded_at.isoformat() if doc.uploaded_at else None,
                        "indexed_at": doc.indexed_at.isoformat() if doc.indexed_at else None,
                        "metadata": {
                            "author": doc.metadata.author,
                            "source": doc.metadata.source,
                            "date_published": doc.metadata.date_published.isoformat() if doc.metadata.date_published else None,
                            "domain": doc.metadata.domain,
                            "risk_categories": doc.metadata.risk_categories,
                            "custom_tags": doc.metadata.custom_tags,
                            "page_count": doc.metadata.page_count,
                            "word_count": doc.metadata.word_count
                        }
                    }
                    for doc_id, doc in documents.items()
                },
                f,
                indent=2,
                default=str
            )
    except Exception as e:
        logger.error(f"Failed to save documents: {str(e)}")


def validate_file(file: UploadFile) -> None:
    """Validate uploaded file."""
    # Check if filename exists
    if not file.filename:
        raise ValidationError(
            message="File name is required",
            field="file"
        )
    
    # Check file extension
    file_ext = Path(file.filename).suffix.lower()
    if not file_ext:
        raise ValidationError(
            message=f"File must have an extension. Allowed types: {', '.join(sorted(ALLOWED_EXTENSIONS))}",
            field="file"
        )
    
    if file_ext not in ALLOWED_EXTENSIONS:
        raise ValidationError(
            message=f"File type '{file_ext}' not allowed. Allowed types: {', '.join(sorted(ALLOWED_EXTENSIONS))}",
            field="file"
        )
    
    # Check content type (warning only, not blocking)
    if file.content_type and not any(
        ext in file.content_type.lower() for ext in ["pdf", "document", "html", "text", "plain", "octet"]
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
                message=f"File size ({len(content) / (1024*1024):.2f} MB) exceeds maximum allowed size of {MAX_FILE_SIZE / (1024*1024):.0f} MB",
                field="file"
            )
        
        # Calculate file hash
        file_hash = calculate_file_hash(content)
        
        # Check for duplicate files
        documents = load_documents()
        for doc in documents.values():
            if doc.file_hash == file_hash:
                logger.warning(f"Duplicate file detected: {file.filename} (hash: {file_hash[:8]}...)")
                # Return existing document
                return DocumentResponse(
                    id=doc.id,
                    title=doc.title,
                    file_type=doc.file_type,
                    status=doc.status,
                    uploaded_at=doc.uploaded_at,
                    indexed_at=doc.indexed_at,
                    metadata=doc.metadata
                )
        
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
        
        # Save document to storage
        save_document(document)
        
        # Process document if ingestion service is available
        if ingestion_service:
            try:
                document = await ingestion_service.process_document(document, content)
                logger.info(f"Document processed: {document.status}")
                # Update document in storage after processing
                save_document(document)
            except Exception as e:
                logger.error(f"Failed to process document: {str(e)}", exc_info=True)
                document.status = DocumentStatus.FAILED
                save_document(document)
        else:
            logger.warning("Ingestion service not available - document not indexed")
        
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
                "message": f"Failed to upload document: {str(e)}",
                "details": {}
            }
        )


@router.post("/documents/{document_id}/reprocess", response_model=DocumentResponse)
async def reprocess_document(
    document_id: str,
    ingestion_service = Depends(get_ingestion_service)
):
    """Reprocess a document (useful for pending or failed documents)."""
    documents = load_documents()
    
    if document_id not in documents:
        raise DocumentNotFoundError(document_id)
    
    doc = documents[document_id]
    
    if not ingestion_service:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail={
                "error": "SERVICE_UNAVAILABLE",
                "message": "Ingestion service is not available",
                "details": {}
            }
        )
    
    # Read file content
    file_path = Path(doc.file_path)
    if not file_path.exists():
        raise DocumentNotFoundError(document_id)
    
    with open(file_path, 'rb') as f:
        file_content = f.read()
    
    # Reprocess document
    try:
        doc = await ingestion_service.process_document(doc, file_content)
        save_document(doc)
        
        return DocumentResponse(
            id=doc.id,
            title=doc.title,
            file_type=doc.file_type,
            status=doc.status,
            uploaded_at=doc.uploaded_at,
            indexed_at=doc.indexed_at,
            metadata=doc.metadata
        )
    except Exception as e:
        logger.error(f"Failed to reprocess document {document_id}: {str(e)}", exc_info=True)
        doc.status = DocumentStatus.FAILED
        save_document(doc)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "error": "PROCESSING_ERROR",
                "message": f"Failed to reprocess document: {str(e)}",
                "details": {}
            }
        )


@router.post("/documents/reprocess-all", response_model=List[DocumentResponse])
async def reprocess_all_pending_documents(
    ingestion_service = Depends(get_ingestion_service)
):
    """Reprocess all pending or failed documents."""
    if not ingestion_service:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail={
                "error": "SERVICE_UNAVAILABLE",
                "message": "Ingestion service is not available",
                "details": {}
            }
        )
    
    documents = load_documents()
    pending_docs = [
        doc for doc in documents.values()
        if doc.status in [DocumentStatus.PENDING, DocumentStatus.FAILED]
    ]
    
    if not pending_docs:
        return []
    
    results = []
    for doc in pending_docs:
        try:
            file_path = Path(doc.file_path)
            if not file_path.exists():
                logger.warning(f"File not found for document {doc.id}: {doc.file_path}")
                continue
            
            with open(file_path, 'rb') as f:
                file_content = f.read()
            
            doc = await ingestion_service.process_document(doc, file_content)
            save_document(doc)
            
            results.append(DocumentResponse(
                id=doc.id,
                title=doc.title,
                file_type=doc.file_type,
                status=doc.status,
                uploaded_at=doc.uploaded_at,
                indexed_at=doc.indexed_at,
                metadata=doc.metadata
            ))
        except Exception as e:
            logger.error(f"Failed to reprocess document {doc.id}: {str(e)}", exc_info=True)
            doc.status = DocumentStatus.FAILED
            save_document(doc)
            results.append(DocumentResponse(
                id=doc.id,
                title=doc.title,
                file_type=doc.file_type,
                status=doc.status,
                uploaded_at=doc.uploaded_at,
                indexed_at=doc.indexed_at,
                metadata=doc.metadata
            ))
    
    return results


@router.post("/documents/recover", response_model=List[DocumentResponse])
async def recover_documents_endpoint(
    ingestion_service = Depends(get_ingestion_service)
):
    """Manually trigger document recovery from existing files."""
    logger.info("Manual document recovery triggered")
    documents = recover_documents_from_files()
    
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
        for doc in documents.values()
    ]


@router.get("/documents", response_model=List[DocumentResponse])
async def list_documents(
    limit: int = 50,
    offset: int = 0,
    ingestion_service = Depends(get_ingestion_service)
):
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
    
    # Load documents from storage
    documents = load_documents()
    
    # Convert to list and sort by uploaded_at (newest first)
    doc_list = sorted(
        documents.values(),
        key=lambda d: d.uploaded_at or datetime.min,
        reverse=True
    )
    
    # Apply pagination
    paginated_docs = doc_list[offset:offset + limit]
    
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
        for doc in paginated_docs
    ]


@router.get("/documents/{document_id}", response_model=DocumentResponse)
async def get_document(
    document_id: str,
    ingestion_service = Depends(get_ingestion_service)
):
    """Get a specific document by ID."""
    documents = load_documents()
    
    if document_id not in documents:
        raise DocumentNotFoundError(document_id)
    
    doc = documents[document_id]
    return DocumentResponse(
        id=doc.id,
        title=doc.title,
        file_type=doc.file_type,
        status=doc.status,
        uploaded_at=doc.uploaded_at,
        indexed_at=doc.indexed_at,
        metadata=doc.metadata
    )


@router.delete("/documents/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_document(
    document_id: str,
    ingestion_service = Depends(get_ingestion_service)
):
    """Delete a document by ID."""
    documents = load_documents()
    
    if document_id not in documents:
        raise DocumentNotFoundError(document_id)
    
    doc = documents[document_id]
    
    # Delete file if it exists
    file_path = Path(doc.file_path)
    if file_path.exists():
        try:
            file_path.unlink()
            logger.info(f"Deleted file: {file_path}")
        except Exception as e:
            logger.warning(f"Failed to delete file {file_path}: {str(e)}")
    
    # Remove from storage
    del documents[document_id]
    
    # Save updated documents
    try:
        DOCUMENTS_STORAGE_FILE.parent.mkdir(parents=True, exist_ok=True)
        with open(DOCUMENTS_STORAGE_FILE, 'w', encoding='utf-8') as f:
            json.dump(
                {
                    doc_id: {
                        "id": doc.id,
                        "title": doc.title,
                        "file_path": doc.file_path,
                        "file_type": doc.file_type,
                        "file_hash": doc.file_hash,
                        "status": doc.status.value if hasattr(doc.status, 'value') else str(doc.status),
                        "uploaded_at": doc.uploaded_at.isoformat() if doc.uploaded_at else None,
                        "indexed_at": doc.indexed_at.isoformat() if doc.indexed_at else None,
                        "metadata": {
                            "author": doc.metadata.author,
                            "source": doc.metadata.source,
                            "date_published": doc.metadata.date_published.isoformat() if doc.metadata.date_published else None,
                            "domain": doc.metadata.domain,
                            "risk_categories": doc.metadata.risk_categories,
                            "custom_tags": doc.metadata.custom_tags,
                            "page_count": doc.metadata.page_count,
                            "word_count": doc.metadata.word_count
                        }
                    }
                    for doc_id, doc in documents.items()
                },
                f,
                indent=2,
                default=str
            )
    except Exception as e:
        logger.error(f"Failed to save documents after deletion: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "error": "DELETE_ERROR",
                "message": f"Failed to delete document: {str(e)}",
                "details": {}
            }
        )


@router.get("/documents/{document_id}/download")
async def download_document(
    document_id: str,
    ingestion_service = Depends(get_ingestion_service)
):
    """Download the original document file."""
    documents = load_documents()
    
    if document_id not in documents:
        raise DocumentNotFoundError(document_id)
    
    doc = documents[document_id]
    file_path = Path(doc.file_path)
    
    if not file_path.exists():
        raise DocumentNotFoundError(document_id)
    
    return FileResponse(
        path=file_path,
        filename=doc.title,
        media_type='application/octet-stream'
    )
