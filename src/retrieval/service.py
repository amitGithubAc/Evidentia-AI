"""Retrieval service for semantic search and evidence retrieval."""

import logging
import math
from typing import List, Optional
from datetime import datetime
from src.core.models import (
    Evidence,
    QueryFilters,
    QueryOptions,
    Chunk,
    ChunkMetadata,
    DocumentMetadata
)
from src.api.config import settings
from src.retrieval.qdrant_client import QdrantClientWrapper
from src.ingestion.embedding_service import EmbeddingService
from qdrant_client.models import Filter, FieldCondition, MatchAny, Range

logger = logging.getLogger(__name__)


class RetrievalService:
    """Service for retrieving evidence from document knowledge base."""
    
    def __init__(self):
        """Initialize retrieval service."""
        logger.info("Initializing RetrievalService...")
        self.qdrant_host = settings.qdrant_host
        self.qdrant_port = settings.qdrant_port
        self.collection_name = settings.qdrant_collection_name
        
        try:
            self.qdrant_client = QdrantClientWrapper()
            self.embedding_service = EmbeddingService()
            logger.info("RetrievalService initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize RetrievalService: {str(e)}")
            self.qdrant_client = None
            self.embedding_service = None
    
    def _build_filter(self, filters: Optional[QueryFilters]) -> Optional[Filter]:
        """Build Qdrant filter from query filters."""
        if not filters:
            return None
        
        conditions = []
        
        # Date range filter
        if filters.date_range:
            start_date, end_date = filters.date_range
            conditions.append(
                FieldCondition(
                    key="date_published",
                    range=Range(
                        gte=start_date.timestamp(),
                        lte=end_date.timestamp()
                    )
                )
            )
        
        # Domain filter
        if filters.domain:
            conditions.append(
                FieldCondition(
                    key="domain",
                    match=MatchAny(any=filters.domain)
                )
            )
        
        # Risk category filter
        if filters.risk_category:
            conditions.append(
                FieldCondition(
                    key="risk_categories",
                    match=MatchAny(any=filters.risk_category)
                )
            )
        
        return Filter(must=conditions) if conditions else None
    
    def _calculate_confidence(
        self,
        evidences: List[Evidence]
    ) -> float:
        """
        Calculate confidence score from evidences.
        
        Formula:
        - Mean relevance (40%)
        - Source diversity (30%)
        - Source freshness (20%)
        - Source authority (10%)
        """
        if not evidences:
            return 0.0
        
        # Mean relevance
        mean_relevance = sum(e.relevance_score for e in evidences) / len(evidences)
        
        # Source diversity
        unique_docs = len(set(e.chunk.document_id for e in evidences))
        diversity_score = min(unique_docs / 5, 1.0)
        
        # Source freshness
        now = datetime.utcnow()
        freshness_scores = []
        for e in evidences:
            if e.document_metadata.date_published:
                age_days = (now - e.document_metadata.date_published).days
                freshness = math.exp(-age_days / 365)  # Exponential decay (1 year half-life)
                freshness_scores.append(freshness)
        mean_freshness = sum(freshness_scores) / len(freshness_scores) if freshness_scores else 0.5
        
        # Source authority (default: 0.5)
        authority_score = 0.5
        
        # Weighted combination
        confidence = (
            0.4 * mean_relevance +
            0.3 * diversity_score +
            0.2 * mean_freshness +
            0.1 * authority_score
        )
        
        return round(min(confidence, 1.0), 2)
    
    async def retrieve(
        self,
        query: str,
        filters: Optional[QueryFilters] = None,
        max_results: int = 5
    ) -> List[Evidence]:
        """
        Retrieve evidence for a query.
        
        Args:
            query: Query string
            filters: Optional query filters
            max_results: Maximum number of results to return
            
        Returns:
            List of Evidence objects
        """
        if not self.qdrant_client or not self.embedding_service:
            logger.error("RetrievalService not properly initialized")
            return []
        
        logger.info(f"Retrieving evidence for query: {query[:100]}...")
        
        try:
            # Generate query embedding
            query_embedding = self.embedding_service.generate_embedding(query)
            if not query_embedding:
                logger.error("Failed to generate query embedding")
                return []
            
            # Build filter
            qdrant_filter = self._build_filter(filters)
            
            # Search in Qdrant
            top_k = settings.default_top_k
            score_threshold = 0.5
            
            search_results = self.qdrant_client.search(
                query_vector=query_embedding,
                limit=top_k,
                score_threshold=score_threshold,
                filter=qdrant_filter
            )
            
            if not search_results:
                logger.warning("No search results found")
                return []
            
            # Convert to Evidence objects
            evidences = []
            seen_docs = set()
            
            for result in search_results:
                payload = result["payload"]
                
                # Skip if we already have enough from this document
                doc_id = payload.get("document_id")
                if doc_id in seen_docs and len(evidences) >= max_results:
                    continue
                
                # Create Chunk object
                chunk = Chunk(
                    id=result["id"],
                    document_id=doc_id,
                    text=payload.get("text", ""),
                    embedding=None,  # Don't return full embedding
                    metadata=ChunkMetadata(
                        chunk_index=payload.get("chunk_index", 0),
                        char_start=payload.get("char_start", 0),
                        char_end=payload.get("char_end", 0),
                        page_number=payload.get("page_number"),
                        section_title=payload.get("section_title"),
                        previous_chunk_id=payload.get("previous_chunk_id"),
                        next_chunk_id=payload.get("next_chunk_id")
                    )
                )
                
                # Create DocumentMetadata
                doc_metadata = DocumentMetadata(
                    author=payload.get("author"),
                    source=payload.get("source"),
                    date_published=datetime.fromisoformat(payload["date_published"]) if payload.get("date_published") else None,
                    domain=payload.get("domain"),
                    risk_categories=payload.get("risk_categories", []),
                    custom_tags=payload.get("custom_tags", []),
                    page_count=payload.get("page_count"),
                    word_count=payload.get("word_count")
                )
                
                # Create Evidence
                evidence = Evidence(
                    chunk=chunk,
                    relevance_score=result["score"],
                    document_metadata=doc_metadata,
                    retrieved_at=datetime.utcnow()
                )
                
                evidences.append(evidence)
                seen_docs.add(doc_id)
                
                if len(evidences) >= max_results:
                    break
            
            logger.info(f"Retrieved {len(evidences)} evidence items")
            return evidences
            
        except Exception as e:
            logger.error(f"Failed to retrieve evidence: {str(e)}", exc_info=True)
            return []
    
    def calculate_confidence(self, evidences: List[Evidence]) -> float:
        """Calculate confidence score from evidences."""
        return self._calculate_confidence(evidences)
