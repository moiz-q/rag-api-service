"""
Pydantic models for API requests and responses.
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime


# Request Models

class IngestRequest(BaseModel):
    """Request model for document ingestion."""
    content: str = Field(..., description="Document content to ingest")
    metadata: Optional[Dict[str, Any]] = Field(default={}, description="Document metadata")
    
    class Config:
        json_schema_extra = {
            "example": {
                "content": "Python is a high-level programming language.",
                "metadata": {"source": "python_docs", "author": "Guido"}
            }
        }


class QueryRequest(BaseModel):
    """Request model for RAG query."""
    question: str = Field(..., description="Question to ask the RAG system")
    top_k: Optional[int] = Field(default=3, description="Number of documents to retrieve")
    include_sources: Optional[bool] = Field(default=True, description="Include source documents in response")
    
    class Config:
        json_schema_extra = {
            "example": {
                "question": "What is Python?",
                "top_k": 3,
                "include_sources": True
            }
        }


# Response Models

class SourceDocument(BaseModel):
    """Source document in query response."""
    content: str = Field(..., description="Document content")
    metadata: Dict[str, Any] = Field(default={}, description="Document metadata")
    relevance_score: float = Field(..., description="Relevance score (0-1)")


class QueryResponse(BaseModel):
    """Response model for RAG query."""
    answer: str = Field(..., description="Generated answer")
    sources: Optional[List[SourceDocument]] = Field(default=[], description="Source documents used")
    response_time_ms: int = Field(..., description="Response time in milliseconds")
    cached: bool = Field(default=False, description="Whether response was cached")


class IngestResponse(BaseModel):
    """Response model for document ingestion."""
    success: bool = Field(..., description="Whether ingestion was successful")
    document_id: str = Field(..., description="Unique document ID")
    chunks_created: int = Field(..., description="Number of chunks created")
    message: str = Field(..., description="Status message")


class HealthResponse(BaseModel):
    """Response model for health check."""
    status: str = Field(..., description="Service status")
    timestamp: datetime = Field(..., description="Current timestamp")
    models: Dict[str, str] = Field(..., description="Model information")
    documents_indexed: int = Field(..., description="Number of documents indexed")


class DocumentInfo(BaseModel):
    """Document information."""
    id: str = Field(..., description="Document ID")
    metadata: Dict[str, Any] = Field(..., description="Document metadata")
    chunks: int = Field(..., description="Number of chunks")
    created_at: datetime = Field(..., description="Creation timestamp")


class DocumentListResponse(BaseModel):
    """Response model for document list."""
    documents: List[DocumentInfo] = Field(..., description="List of documents")
    total: int = Field(..., description="Total number of documents")


class MetricsResponse(BaseModel):
    """Response model for metrics."""
    total_requests: int = Field(..., description="Total API requests")
    total_queries: int = Field(..., description="Total queries")
    total_ingestions: int = Field(..., description="Total ingestions")
    cache_hit_rate: float = Field(..., description="Cache hit rate (0-1)")
    average_response_time_ms: float = Field(..., description="Average response time")
    uptime_seconds: int = Field(..., description="Service uptime in seconds")


class ErrorResponse(BaseModel):
    """Error response model."""
    error: str = Field(..., description="Error type")
    detail: str = Field(..., description="Error details")
    timestamp: datetime = Field(default_factory=datetime.now, description="Error timestamp")
