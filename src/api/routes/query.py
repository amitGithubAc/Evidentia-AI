"""Query endpoints for RAG-based question answering."""

import logging
import time
import uuid
from fastapi import APIRouter, Depends, HTTPException, status
from src.core.models import (
    QueryRequest,
    QueryResponse,
    ResponseMetadata,
    DocumentStatus
)
from src.core.exceptions import (
    InsufficientEvidenceError,
    ServiceUnavailableError,
    LLMGenerationError
)
from src.api.dependencies import get_retrieval_service, get_intelligence_service
from src.api.config import settings

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/query", response_model=QueryResponse)
async def query_documents(
    request: QueryRequest,
    retrieval_service = Depends(get_retrieval_service),
    intelligence_service = Depends(get_intelligence_service)
):
    """
    Query documents using RAG pipeline.
    
    This endpoint:
    1. Generates query embedding
    2. Performs semantic search
    3. Retrieves relevant evidence
    4. Generates evidence-based response with citations
    5. Returns structured response with confidence score
    """
    query_id = str(uuid.uuid4())
    start_time = time.time()
    
    logger.info(f"Processing query: {query_id} - {request.query[:100]}...")
    
    try:
        # Check if services are available
        if retrieval_service is None:
            raise ServiceUnavailableError("retrieval", "Retrieval service is not initialized")
        if intelligence_service is None:
            raise ServiceUnavailableError("intelligence", "Intelligence service is not initialized")
        
        # Step 1: Retrieve evidence
        retrieval_start = time.time()
        
        max_sources = request.options.max_sources if request.options else settings.default_max_sources
        evidences = await retrieval_service.retrieve(
            query=request.query,
            filters=request.filters,
            max_results=max_sources
        )
        
        retrieval_time_ms = int((time.time() - retrieval_start) * 1000)
        
        if not evidences:
            # Check if there are any documents in the system
            try:
                import json
                from pathlib import Path
                from src.api.config import settings
                from src.core.models import DocumentStatus
                
                storage_file = Path(settings.documents_dir) / ".documents.json"
                if storage_file.exists():
                    with open(storage_file, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                        documents = list(data.values())
                        indexed_docs = [d for d in documents if d.get('status') == 'indexed']
                        pending_docs = [d for d in documents if d.get('status') == 'pending']
                        processing_docs = [d for d in documents if d.get('status') == 'processing']
                        failed_docs = [d for d in documents if d.get('status') == 'failed']
                        
                        if not documents:
                            raise InsufficientEvidenceError(
                                message="No documents have been uploaded yet. Please upload documents first.",
                                confidence=0.0,
                                sources_retrieved=0
                            )
                        elif not indexed_docs:
                            status_msg = []
                            if pending_docs:
                                status_msg.append(f"{len(pending_docs)} pending")
                            if processing_docs:
                                status_msg.append(f"{len(processing_docs)} processing")
                            if failed_docs:
                                status_msg.append(f"{len(failed_docs)} failed")
                            
                            raise InsufficientEvidenceError(
                                message=f"No documents are indexed yet. Document status: {', '.join(status_msg) if status_msg else 'none'}. Please wait for documents to finish processing or check for errors.",
                                confidence=0.0,
                                sources_retrieved=0
                            )
                        else:
                            raise InsufficientEvidenceError(
                                message=f"No evidence found for this query. Try rephrasing your question or check if documents contain relevant information. ({len(indexed_docs)} document(s) indexed)",
                                confidence=0.0,
                                sources_retrieved=0
                            )
                else:
                    raise InsufficientEvidenceError(
                        message="No documents have been uploaded yet. Please upload documents first.",
                        confidence=0.0,
                        sources_retrieved=0
                    )
            except InsufficientEvidenceError:
                raise
            except Exception as e:
                logger.warning(f"Could not check document status: {str(e)}")
                raise InsufficientEvidenceError(
                    message="No evidence found for this query. Please upload documents first.",
                    confidence=0.0,
                    sources_retrieved=0
                )
        
        # Step 2: Calculate confidence
        confidence_score = retrieval_service.calculate_confidence(evidences)
        
        # Check confidence threshold
        threshold = request.filters.confidence_threshold if request.filters else settings.default_confidence_threshold
        if confidence_score < threshold:
            raise InsufficientEvidenceError(
                message=f"Confidence score ({confidence_score:.2f}) below threshold ({threshold:.2f}). Try rephrasing or adjusting filters.",
                confidence=confidence_score,
                sources_retrieved=len(evidences)
            )
        
        # Step 3: Generate response
        generation_start = time.time()
        
        include_reasoning = request.options.include_reasoning if request.options else False
        response_data = await intelligence_service.generate_response(
            query=request.query,
            evidences=evidences,
            include_reasoning=include_reasoning
        )
        
        generation_time_ms = int((time.time() - generation_start) * 1000)
        
        # Step 4: Extract citations (already extracted in intelligence service)
        citations = response_data.get("citations", [])
        
        # Step 5: Build response
        total_time = time.time() - start_time
        logger.info(f"Query {query_id} completed in {total_time:.3f}s (confidence: {confidence_score})")
        
        return QueryResponse(
            query_id=query_id,
            query_echo=request.query,
            confidence_score=confidence_score,
            summary=response_data["summary"],
            risk_indicators=response_data.get("risk_indicators", []),
            citations=citations,
            reasoning_trace=response_data.get("reasoning_trace"),
            metadata=ResponseMetadata(
                retrieval_time_ms=retrieval_time_ms,
                generation_time_ms=generation_time_ms,
                sources_retrieved=len(evidences),
                sources_used=len(citations),
                model_used=settings.anthropic_model
            )
        )
        
    except InsufficientEvidenceError as e:
        logger.warning(f"Query {query_id} failed: {e.message}")
        raise
    
    except ServiceUnavailableError as e:
        logger.error(f"Query {query_id} failed: Service unavailable - {e.message}")
        raise
    
    except LLMGenerationError as e:
        logger.error(f"Query {query_id} failed: LLM generation error - {e.message}")
        raise
    
    except Exception as e:
        logger.error(f"Query {query_id} failed with unexpected error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "error": "INTERNAL_SERVER_ERROR",
                "message": "An unexpected error occurred while processing the query.",
                "details": {}
            }
        )
