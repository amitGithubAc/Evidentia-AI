"""Qdrant client wrapper for vector database operations."""

import logging
from typing import List, Optional, Dict, Any
from qdrant_client import QdrantClient
from qdrant_client.models import (
    Distance,
    VectorParams,
    PointStruct,
    Filter,
    FieldCondition,
    MatchValue,
    Range,
    CollectionStatus
)
from qdrant_client.http import models
from datetime import datetime
from src.api.config import settings

logger = logging.getLogger(__name__)


class QdrantClientWrapper:
    """Wrapper for Qdrant client operations."""
    
    def __init__(self):
        """Initialize Qdrant client."""
        self.host = settings.qdrant_host
        self.port = settings.qdrant_port
        self.collection_name = settings.qdrant_collection_name
        self.vector_size = settings.embedding_dimensions
        
        # Determine if using HTTPS (Qdrant Cloud) or HTTP (local)
        use_https = self.port == 443 or self.host.endswith('.qdrant.io') or self.host.endswith('.cloud.qdrant.io')
        url = f"{'https' if use_https else 'http'}://{self.host}:{self.port}"
        
        try:
            if use_https:
                # For Qdrant Cloud, use HTTPS
                self.client = QdrantClient(url=url, timeout=10)
            else:
                # For local Qdrant, use host/port
                self.client = QdrantClient(host=self.host, port=self.port, timeout=5)
            logger.info(f"Connected to Qdrant at {url}")
            self._ensure_collection()
        except Exception as e:
            logger.error(f"Failed to connect to Qdrant at {url}: {str(e)}")
            if not use_https:
                logger.error("For local Qdrant, ensure Docker is running and Qdrant is started:")
                logger.error("  docker run -d --name qdrant -p 6333:6333 qdrant/qdrant")
            else:
                logger.error("For Qdrant Cloud, check your cluster URL and API key in .env")
            # Don't raise - allow graceful degradation
            self.client = None
    
    def _ensure_collection(self):
        """Ensure collection exists, create if not."""
        if not self.client:
            return
        
        try:
            collections = self.client.get_collections().collections
            collection_names = [col.name for col in collections]
            
            if self.collection_name not in collection_names:
                logger.info(f"Creating collection: {self.collection_name}")
                self.client.create_collection(
                    collection_name=self.collection_name,
                    vectors_config=VectorParams(
                        size=self.vector_size,
                        distance=Distance.COSINE
                    )
                )
                logger.info(f"Collection '{self.collection_name}' created successfully")
            else:
                logger.info(f"Collection '{self.collection_name}' already exists")
        except Exception as e:
            logger.error(f"Failed to ensure collection: {str(e)}")
            raise
    
    def upsert_points(
        self,
        points: List[Dict[str, Any]]
    ) -> bool:
        """
        Upsert points (chunks) into collection.
        
        Args:
            points: List of point dictionaries with:
                - id: Point ID (str)
                - vector: Embedding vector (List[float])
                - payload: Metadata dict
        
        Returns:
            True if successful
        """
        if not self.client:
            raise ConnectionError(f"Qdrant client not connected. Please start Qdrant: docker run -p 6333:6333 qdrant/qdrant")
        
        try:
            qdrant_points = [
                PointStruct(
                    id=point["id"],
                    vector=point["vector"],
                    payload=point["payload"]
                )
                for point in points
            ]
            
            self.client.upsert(
                collection_name=self.collection_name,
                points=qdrant_points
            )
            logger.info(f"Upserted {len(points)} points to collection")
            return True
        except Exception as e:
            logger.error(f"Failed to upsert points: {str(e)}")
            raise
    
    def search(
        self,
        query_vector: List[float],
        limit: int = 20,
        score_threshold: float = 0.5,
        filter: Optional[Filter] = None
    ) -> List[Dict[str, Any]]:
        """
        Search for similar vectors.
        
        Args:
            query_vector: Query embedding vector
            limit: Maximum number of results
            score_threshold: Minimum similarity score
            filter: Optional metadata filter
        
        Returns:
            List of search results with score and payload
        """
        if not self.client:
            logger.error("Qdrant client not connected")
            return []
        
        try:
            results = self.client.search(
                collection_name=self.collection_name,
                query_vector=query_vector,
                limit=limit,
                score_threshold=score_threshold,
                query_filter=filter
            )
            
            return [
                {
                    "id": result.id,
                    "score": result.score,
                    "payload": result.payload
                }
                for result in results
            ]
        except Exception as e:
            logger.error(f"Search failed: {str(e)}")
            raise
    
    def delete_points(
        self,
        point_ids: List[str]
    ) -> bool:
        """
        Delete points by IDs.
        
        Args:
            point_ids: List of point IDs to delete
        
        Returns:
            True if successful
        """
        try:
            self.client.delete(
                collection_name=self.collection_name,
                points_selector=models.PointIdsList(
                    points=point_ids
                )
            )
            logger.info(f"Deleted {len(point_ids)} points")
            return True
        except Exception as e:
            logger.error(f"Failed to delete points: {str(e)}")
            raise
    
    def get_collection_info(self) -> Dict[str, Any]:
        """Get collection information."""
        try:
            info = self.client.get_collection(self.collection_name)
            return {
                "name": info.name,
                "points_count": info.points_count,
                "vectors_count": info.vectors_count,
                "status": info.status
            }
        except Exception as e:
            logger.error(f"Failed to get collection info: {str(e)}")
            raise

