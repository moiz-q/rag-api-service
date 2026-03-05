"""
API routes for RAG service.
"""

import time
import hashlib
import json
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from typing import Dict

from api.models import (
    IngestRequest, IngestResponse,
    QueryRequest, QueryResponse,
    HealthResponse, DocumentListResponse,
    MetricsResponse, SourceDocument
)
from api.dependencies import verify_api_key, check_rate_limit, get_rag_engine
from config import CACHE_ENABLED, CACHE_TTL, LLM_MODEL, EMBEDDING_MODEL

# Router
router = APIRouter()

# Simple in-memory cache (use Redis in production)
response_cache: Dict[str, tuple] = {}

# Metrics storage
metrics = {
    "total_requests": 0,
    "total_queries": 0,
    "total_ingestions": 0,
    "cache_hits": 0,
    "cache_misses": 0,
    "response_times": [],
    "start_time": time.time()
}


def get_cache_key(question: str, top_k: int) -> str:
    """Generate cache key from query parameters."""
    key_str = f"{question}:{top_k}"
    return hashlib.md5(key_str.encode()).hexdigest()


def get_from_cache(cache_key: str):
    """Get response from cache if available and not expired."""
    if not CACHE_ENABLED:
        return None
    
    if cache_key in response_cache:
        cached_response, cached_time = response_cache[cache_key]
        if time.time() - cached_time < CACHE_TTL:
            metrics["cache_hits"] += 1
            return cached_response, cached_time
        else:
            # Expired, remove from cache
            del response_cache[cache_key]
    
    metrics["cache_misses"] += 1
    return None


def save_to_cache(cache_key: str, response):
    """Save response to cache."""
    if CACHE_ENABLED:
        response_cache[cache_key] = (response, time.time())


@router.get("/health", response_model=HealthResponse, tags=["System"])
async def health_check(rag_engine=Depends(get_rag_engine)):
    """
    Health check endpoint.
    
    Returns service status and model information.
    """
    return HealthResponse(
        status="healthy",
        timestamp=datetime.now(),
        models={
            "llm": LLM_MODEL,
            "embedding": EMBEDDING_MODEL
        },
        documents_indexed=rag_engine.get_document_count()
    )


@router.post("/ingest", response_model=IngestResponse, tags=["Documents"])
async def ingest_document(
    request: IngestRequest,
    api_key: str = Depends(check_rate_limit),
    rag_engine=Depends(get_rag_engine)
):
    """
    Ingest a document into the knowledge base.
    
    - **content**: Document content to ingest
    - **metadata**: Optional metadata (source, author, etc.)
    """
    metrics["total_requests"] += 1
    metrics["total_ingestions"] += 1
    
    start_time = time.time()
    
    try:
        result = await rag_engine.ingest_document(
            content=request.content,
            metadata=request.metadata
        )
        
        response_time = int((time.time() - start_time) * 1000)
        metrics["response_times"].append(response_time)
        
        return IngestResponse(
            success=True,
            document_id=result["document_id"],
            chunks_created=result["chunks_created"],
            message="Document ingested successfully"
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ingestion failed: {str(e)}")


@router.post("/query", response_model=QueryResponse, tags=["Query"])
async def query_rag(
    request: QueryRequest,
    api_key: str = Depends(check_rate_limit),
    rag_engine=Depends(get_rag_engine)
):
    """
    Query the RAG system.
    
    - **question**: Question to ask
    - **top_k**: Number of documents to retrieve (default: 3)
    - **include_sources**: Include source documents in response (default: true)
    """
    metrics["total_requests"] += 1
    metrics["total_queries"] += 1
    
    start_time = time.time()
    
    # Check cache
    cache_key = get_cache_key(request.question, request.top_k)
    cached = get_from_cache(cache_key)
    
    if cached:
        cached_response, cached_time = cached
        cache_age = int(time.time() - cached_time)
        
        # Add cache headers
        cached_response["cached"] = True
        cached_response["cache_age_seconds"] = cache_age
        
        return QueryResponse(**cached_response)
    
    # Execute query
    try:
        result = await rag_engine.query(
            question=request.question,
            top_k=request.top_k
        )
        
        response_time = int((time.time() - start_time) * 1000)
        metrics["response_times"].append(response_time)
        
        # Build response
        sources = []
        if request.include_sources:
            for doc in result["sources"]:
                sources.append(SourceDocument(
                    content=doc["content"],
                    metadata=doc["metadata"],
                    relevance_score=doc["score"]
                ))
        
        response_data = {
            "answer": result["answer"],
            "sources": sources,
            "response_time_ms": response_time,
            "cached": False
        }
        
        # Save to cache
        save_to_cache(cache_key, response_data)
        
        return QueryResponse(**response_data)
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Query failed: {str(e)}")


@router.post("/query/stream", tags=["Query"])
async def query_rag_stream(
    request: QueryRequest,
    api_key: str = Depends(check_rate_limit),
    rag_engine=Depends(get_rag_engine)
):
    """
    Query the RAG system with streaming response.
    
    Returns Server-Sent Events (SSE) with tokens as they're generated.
    """
    metrics["total_requests"] += 1
    metrics["total_queries"] += 1
    
    async def generate():
        try:
            async for chunk in rag_engine.query_stream(
                question=request.question,
                top_k=request.top_k
            ):
                # Send token
                if "token" in chunk:
                    yield f"data: {json.dumps({'token': chunk['token']})}\n\n"
                
                # Send sources when done
                elif "done" in chunk and chunk["done"]:
                    sources = []
                    if request.include_sources and "sources" in chunk:
                        for doc in chunk["sources"]:
                            sources.append({
                                "content": doc["content"],
                                "metadata": doc["metadata"],
                                "relevance_score": doc["score"]
                            })
                    
                    yield f"data: {json.dumps({'done': True, 'sources': sources})}\n\n"
        
        except Exception as e:
            yield f"data: {json.dumps({'error': str(e)})}\n\n"
    
    return StreamingResponse(
        generate(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
        }
    )


@router.get("/documents", response_model=DocumentListResponse, tags=["Documents"])
async def list_documents(
    api_key: str = Depends(verify_api_key),
    rag_engine=Depends(get_rag_engine)
):
    """
    List all ingested documents.
    """
    metrics["total_requests"] += 1
    
    documents = rag_engine.list_documents()
    
    return DocumentListResponse(
        documents=documents,
        total=len(documents)
    )


@router.delete("/documents/{document_id}", tags=["Documents"])
async def delete_document(
    document_id: str,
    api_key: str = Depends(check_rate_limit),
    rag_engine=Depends(get_rag_engine)
):
    """
    Delete a document from the knowledge base.
    """
    metrics["total_requests"] += 1
    
    try:
        await rag_engine.delete_document(document_id)
        return {"success": True, "message": "Document deleted successfully"}
    except Exception as e:
        raise HTTPException(status_code=404, detail=f"Document not found: {str(e)}")


@router.get("/metrics", response_model=MetricsResponse, tags=["System"])
async def get_metrics(api_key: str = Depends(verify_api_key)):
    """
    Get API usage metrics.
    """
    total_cache_requests = metrics["cache_hits"] + metrics["cache_misses"]
    cache_hit_rate = metrics["cache_hits"] / total_cache_requests if total_cache_requests > 0 else 0
    
    avg_response_time = (
        sum(metrics["response_times"]) / len(metrics["response_times"])
        if metrics["response_times"] else 0
    )
    
    uptime = int(time.time() - metrics["start_time"])
    
    return MetricsResponse(
        total_requests=metrics["total_requests"],
        total_queries=metrics["total_queries"],
        total_ingestions=metrics["total_ingestions"],
        cache_hit_rate=cache_hit_rate,
        average_response_time_ms=avg_response_time,
        uptime_seconds=uptime
    )
