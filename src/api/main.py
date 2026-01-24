"""FastAPI main application for Evidentia AI."""

import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from src.api.middleware import setup_middleware
from src.api.dependencies import set_services
from src.api.config import settings
from src.core.exceptions import EvidentiaException
from src.api.dependencies import handle_evidentia_exception
from src.api.routes import query, documents, health

# Import service classes
from src.ingestion import IngestionService
from src.retrieval import RetrievalService
from src.intelligence import IntelligenceService

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for startup and shutdown."""
    # Startup
    logger.info("Starting Evidentia AI API...")
    
    # Initialize services
    try:
        logger.info("Initializing services...")
        ingestion_service = IngestionService()
        retrieval_service = RetrievalService()
        intelligence_service = IntelligenceService()
        
        # Set global service instances
        set_services(ingestion_service, retrieval_service, intelligence_service)
        
        logger.info("All services initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize services: {str(e)}", exc_info=True)
        logger.warning("Continuing without services - API will have limited functionality")
    
    logger.info("Evidentia AI API started successfully")
    
    yield
    
    # Shutdown
    logger.info("Shutting down Evidentia AI API...")


# Create FastAPI app
app = FastAPI(
    title=settings.api_title,
    description=settings.api_description,
    version=settings.api_version,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan
)

# Setup middleware
setup_middleware(app, settings)

# Register exception handlers
@app.exception_handler(EvidentiaException)
async def evidentia_exception_handler(request: Request, exc: EvidentiaException):
    """Handle EvidentiaException."""
    http_exc = handle_evidentia_exception(exc)
    return JSONResponse(
        status_code=http_exc.status_code,
        content=http_exc.detail
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Handle general exceptions."""
    logger.error(f"Unhandled exception: {type(exc).__name__}: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": "INTERNAL_SERVER_ERROR",
            "message": "An unexpected error occurred. Please try again later.",
            "details": {}
        }
    )


# Include routers
app.include_router(health.router, tags=["Health"])
app.include_router(query.router, prefix="/api", tags=["Query"])
app.include_router(documents.router, prefix="/api", tags=["Documents"])


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "name": "Evidentia AI",
        "version": settings.api_version,
        "description": settings.api_description,
        "docs": "/docs",
        "health": "/health",
        "api": "/api"
    }
