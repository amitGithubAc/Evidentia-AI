"""Health check endpoints."""

import logging
from datetime import datetime
from fastapi import APIRouter, Depends
from src.core.models import HealthResponse
from src.api.dependencies import get_retrieval_service, get_ingestion_service, get_intelligence_service

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    services = {}
    
    # Check service availability
    retrieval = get_retrieval_service()
    services["retrieval"] = "available" if retrieval is not None else "unavailable"
    
    ingestion = get_ingestion_service()
    services["ingestion"] = "available" if ingestion is not None else "unavailable"
    
    intelligence = get_intelligence_service()
    services["intelligence"] = "available" if intelligence is not None else "unavailable"
    
    # Determine overall status
    # API is healthy even if services aren't initialized (they're optional for basic operation)
    status = "healthy"
    
    return HealthResponse(
        status=status,
        version="1.0.0",
        timestamp=datetime.utcnow(),
        services=services
    )


@router.get("/health/live")
async def liveness():
    """Liveness probe endpoint."""
    return {"status": "alive"}


@router.get("/health/ready")
async def readiness():
    """Readiness probe endpoint."""
    # Check if services are ready
    retrieval = get_retrieval_service()
    ingestion = get_ingestion_service()
    intelligence = get_intelligence_service()
    
    # API is ready even if services aren't initialized (basic operations work)
    if retrieval is None or ingestion is None or intelligence is None:
        return {"status": "ready", "note": "Services not initialized, but API is operational"}
    return {"status": "ready"}

