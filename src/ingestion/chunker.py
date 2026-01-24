"""Text chunking utilities."""

import logging
from typing import List
from src.core.models import Chunk, ChunkMetadata
from src.api.config import settings

logger = logging.getLogger(__name__)


class Chunker:
    """Utility for chunking text into smaller pieces."""
    
    def __init__(self):
        """Initialize chunker."""
        self.chunk_size = settings.chunk_size
        self.chunk_overlap = settings.chunk_overlap
        self.min_chunk_size = 100
        self.max_chunk_size = 1000
    
    def chunk_text(
        self,
        text: str,
        document_id: str,
        chunk_index_offset: int = 0
    ) -> List[Chunk]:
        """
        Chunk text into fixed-size pieces with overlap.
        
        Args:
            text: Text to chunk
            document_id: Document ID
            chunk_index_offset: Starting chunk index
        
        Returns:
            List of Chunk objects
        """
        chunks = []
        start = 0
        chunk_index = chunk_index_offset
        
        while start < len(text):
            # Calculate end position
            end = min(start + self.chunk_size, len(text))
            chunk_text = text[start:end]
            
            # Try to avoid splitting mid-sentence
            if end < len(text):
                last_period = chunk_text.rfind('.')
                last_newline = chunk_text.rfind('\n')
                # Use the later of period or newline
                split_point = max(last_period, last_newline)
                
                if split_point > self.chunk_size * 0.8:  # If in last 20%
                    end = start + split_point + 1
                    chunk_text = text[start:end]
            
            # Ensure minimum chunk size
            if len(chunk_text.strip()) < self.min_chunk_size and end < len(text):
                # Extend chunk if too small
                end = min(start + self.min_chunk_size, len(text))
                chunk_text = text[start:end]
            
            # Create chunk
            chunk_id = f"{document_id}_chunk_{chunk_index}"
            previous_chunk_id = f"{document_id}_chunk_{chunk_index - 1}" if chunk_index > chunk_index_offset else None
            next_chunk_id = f"{document_id}_chunk_{chunk_index + 1}" if end < len(text) else None
            
            chunk = Chunk(
                id=chunk_id,
                document_id=document_id,
                text=chunk_text.strip(),
                embedding=None,  # Will be set later
                metadata=ChunkMetadata(
                    chunk_index=chunk_index,
                    char_start=start,
                    char_end=end,
                    page_number=None,  # Could be extracted from document
                    section_title=None,  # Could be extracted from document
                    previous_chunk_id=previous_chunk_id,
                    next_chunk_id=next_chunk_id
                )
            )
            
            chunks.append(chunk)
            chunk_index += 1
            
            # Move start position with overlap
            start = max(end - self.chunk_overlap, start + 1)
            
            # Break if we've reached the end
            if start >= len(text):
                break
        
        logger.info(f"Chunked text into {len(chunks)} chunks")
        return chunks

