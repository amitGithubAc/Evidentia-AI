"""Embedding service using OpenAI API (Groq doesn't support embeddings)."""

import logging
from typing import List, Optional
from openai import OpenAI
from src.api.config import settings

logger = logging.getLogger(__name__)


class EmbeddingService:
    """Service for generating embeddings using OpenAI API."""
    
    def __init__(self):
        """Initialize embedding service."""
        # Use OpenAI for embeddings (Groq doesn't support embeddings)
        self.api_key = settings.openai_api_key
        self.model = settings.embedding_model
        self.dimensions = settings.embedding_dimensions
        
        if not self.api_key:
            logger.warning("OpenAI API key not found. Embedding generation will fail.")
            logger.warning("Note: Groq API doesn't support embeddings. Please set OPENAI_API_KEY for embeddings.")
            self.client = None
        else:
            try:
                self.client = OpenAI(api_key=self.api_key)
                logger.info(f"EmbeddingService initialized with OpenAI API, model: {self.model}")
            except Exception as e:
                logger.error(f"Failed to initialize OpenAI client: {str(e)}")
                self.client = None
    
    def generate_embedding(self, text: str) -> Optional[List[float]]:
        """
        Generate embedding for a single text.
        
        Args:
            text: Text to embed
        
        Returns:
            Embedding vector or None if error
        """
        if not self.client:
            logger.error("OpenAI client not initialized")
            return None
        
        try:
            response = self.client.embeddings.create(
                model=self.model,
                input=text,
                dimensions=self.dimensions
            )
            return response.data[0].embedding
        except Exception as e:
            logger.error(f"Failed to generate embedding: {str(e)}")
            return None
    
    def generate_embeddings_batch(
        self,
        texts: List[str],
        batch_size: int = 100
    ) -> List[Optional[List[float]]]:
        """
        Generate embeddings for multiple texts in batches.
        
        Args:
            texts: List of texts to embed
            batch_size: Number of texts per batch
        
        Returns:
            List of embedding vectors (None for failed embeddings)
        """
        if not self.client:
            logger.error("OpenAI client not initialized")
            return [None] * len(texts)
        
        embeddings = []
        
        for i in range(0, len(texts), batch_size):
            batch = texts[i:i + batch_size]
            try:
                response = self.client.embeddings.create(
                    model=self.model,
                    input=batch,
                    dimensions=self.dimensions
                )
                batch_embeddings = [item.embedding for item in response.data]
                embeddings.extend(batch_embeddings)
                logger.debug(f"Generated embeddings for batch {i//batch_size + 1}")
            except Exception as e:
                logger.error(f"Failed to generate embeddings for batch: {str(e)}")
                embeddings.extend([None] * len(batch))
        
        return embeddings
