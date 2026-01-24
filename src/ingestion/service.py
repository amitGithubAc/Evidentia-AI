"""Ingestion service for document processing and indexing."""

import logging
import hashlib
import uuid
from datetime import datetime
from pathlib import Path
from typing import Optional, List
from src.core.models import Document, DocumentMetadata, DocumentStatus, Chunk
from src.api.config import settings
from src.ingestion.document_loader import DocumentLoader
from src.ingestion.chunker import Chunker
from src.ingestion.embedding_service import EmbeddingService
from src.retrieval.qdrant_client import QdrantClientWrapper

logger = logging.getLogger(__name__)


class IngestionService:
    """Service for ingesting and indexing documents."""
    
    def __init__(self):
        """Initialize ingestion service."""
        logger.info("Initializing IngestionService...")
        self.documents_dir = Path(settings.documents_dir)
        self.documents_dir.mkdir(parents=True, exist_ok=True)
        
        try:
            self.document_loader = DocumentLoader()
            self.chunker = Chunker()
            self.embedding_service = EmbeddingService()
            self.qdrant_client = QdrantClientWrapper()
            logger.info("IngestionService initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize IngestionService: {str(e)}")
            self.document_loader = None
            self.chunker = None
            self.embedding_service = None
            self.qdrant_client = None
    
    def _calculate_file_hash(self, content: bytes) -> str:
        """Calculate SHA256 hash of file content."""
        return hashlib.sha256(content).hexdigest()
    
    async def process_document(
        self,
        document: Document,
        file_content: Optional[bytes] = None
    ) -> Document:
        """
        Process and index a document.
        
        Args:
            document: Document object
            file_content: Optional file content bytes (if not provided, reads from file_path)
        
        Returns:
            Updated Document object with status
        """
        if not all([self.document_loader, self.chunker, self.embedding_service, self.qdrant_client]):
            logger.error("IngestionService not properly initialized")
            document.status = DocumentStatus.FAILED
            return document
        
        logger.info(f"Processing document: {document.id} - {document.title}")
        document.status = DocumentStatus.PROCESSING
        
        try:
            # Load document text
            if file_content:
                text = self.document_loader.load_from_bytes(file_content, document.file_type)
            else:
                text = self.document_loader.load_document(document.file_path, document.file_type)
            
            if not text:
                raise ValueError("Failed to extract text from document")
            
            logger.info(f"Extracted {len(text)} characters from document")
            
            # Chunk text
            chunks = self.chunker.chunk_text(text, document.id)
            if not chunks:
                raise ValueError("Failed to chunk document")
            
            logger.info(f"Created {len(chunks)} chunks")
            
            # Generate embeddings
            chunk_texts = [chunk.text for chunk in chunks]
            embeddings = self.embedding_service.generate_embeddings_batch(chunk_texts)
            
            # Filter out failed embeddings
            valid_chunks = []
            for chunk, embedding in zip(chunks, embeddings):
                if embedding:
                    chunk.embedding = embedding
                    valid_chunks.append(chunk)
            
            if not valid_chunks:
                raise ValueError("Failed to generate embeddings for any chunks")
            
            logger.info(f"Generated embeddings for {len(valid_chunks)} chunks")
            
            # Prepare points for Qdrant
            points = []
            for chunk in valid_chunks:
                point = {
                    "id": chunk.id,
                    "vector": chunk.embedding,
                    "payload": {
                        "document_id": document.id,
                        "document_title": document.title,
                        "text": chunk.text,
                        "chunk_index": chunk.metadata.chunk_index,
                        "char_start": chunk.metadata.char_start,
                        "char_end": chunk.metadata.char_end,
                        "page_number": chunk.metadata.page_number,
                        "section_title": chunk.metadata.section_title,
                        "previous_chunk_id": chunk.metadata.previous_chunk_id,
                        "next_chunk_id": chunk.metadata.next_chunk_id,
                        # Document metadata
                        "author": document.metadata.author,
                        "source": document.metadata.source,
                        "date_published": document.metadata.date_published.isoformat() if document.metadata.date_published else None,
                        "domain": document.metadata.domain,
                        "risk_categories": document.metadata.risk_categories,
                        "custom_tags": document.metadata.custom_tags,
                        "page_count": document.metadata.page_count,
                        "word_count": document.metadata.word_count
                    }
                }
                points.append(point)
            
            # Upsert to Qdrant
            self.qdrant_client.upsert_points(points)
            logger.info(f"Indexed {len(points)} chunks in Qdrant")
            
            # Update document status
            document.status = DocumentStatus.INDEXED
            document.indexed_at = datetime.utcnow()
            
            logger.info(f"Document {document.id} processed successfully")
            return document
            
        except Exception as e:
            logger.error(f"Failed to process document {document.id}: {str(e)}", exc_info=True)
            document.status = DocumentStatus.FAILED
            return document
    
    async def ingest_document(
        self,
        file_path: str,
        metadata: Optional[DocumentMetadata] = None
    ) -> Document:
        """
        Ingest and index a document.
        
        Args:
            file_path: Path to document file
            metadata: Optional document metadata
            
        Returns:
            Document object
        """
        logger.info(f"Ingesting document: {file_path}")
        
        # Read file content
        file_path_obj = Path(file_path)
        if not file_path_obj.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        with open(file_path_obj, 'rb') as f:
            file_content = f.read()
        
        # Calculate hash
        file_hash = self._calculate_file_hash(file_content)
        
        # Determine file type
        file_ext = file_path_obj.suffix.lower().lstrip('.')
        
        # Generate document ID
        document_id = str(uuid.uuid4())
        
        # Create document metadata if not provided
        if not metadata:
            metadata = DocumentMetadata(
                source=file_path_obj.name,
                custom_tags=[]
            )
        
        # Create document
        document = Document(
            id=document_id,
            title=file_path_obj.name,
            file_path=str(file_path_obj),
            file_type=file_ext,
            file_hash=file_hash,
            status=DocumentStatus.PENDING,
            uploaded_at=datetime.utcnow(),
            metadata=metadata
        )
        
        # Process document
        return await self.process_document(document, file_content)
