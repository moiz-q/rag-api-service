"""
RAG API Service - Main application entry point.

FastAPI application with streaming responses, authentication, rate limiting, and caching.
"""

import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager

from api.routes import router
from rag.engine import RAGEngine
from config import (
    API_TITLE,
    API_VERSION,
    API_DESCRIPTION,
    HOST,
    PORT,
    CORS_ORIGINS
)

# Global RAG engine instance
rag_engine = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events."""
    global rag_engine
    
    # Startup
    print("🚀 Starting RAG API Service...")
    rag_engine = RAGEngine()
    await rag_engine.initialize()
    print(f"✓ RAG Engine initialized with {rag_engine.get_document_count()} documents")
    
    yield
    
    # Shutdown
    print("👋 Shutting down RAG API Service...")
    await rag_engine.cleanup()


# Create FastAPI app
app = FastAPI(
    title=API_TITLE,
    version=API_VERSION,
    description=API_DESCRIPTION,
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(router)


@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "name": API_TITLE,
        "version": API_VERSION,
        "status": "running",
        "docs": "/docs",
        "health": "/health"
    }


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler."""
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error",
            "detail": str(exc)
        }
    )


def main():
    """Run the API server."""
    print(f"""
╔══════════════════════════════════════════════════════════╗
║                  RAG API SERVICE                         ║
╠══════════════════════════════════════════════════════════╣
║  Version: {API_VERSION:<45} ║
║  Docs:    http://{HOST}:{PORT}/docs{' ' * 25} ║
║  Health:  http://{HOST}:{PORT}/health{' ' * 23} ║
╚══════════════════════════════════════════════════════════╝
    """)
    
    uvicorn.run(
        "main:app",
        host=HOST,
        port=PORT,
        reload=True,  # Auto-reload on code changes (dev only)
        log_level="info"
    )


if __name__ == "__main__":
    main()
