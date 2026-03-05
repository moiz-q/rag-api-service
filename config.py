"""
Configuration settings for RAG API Service.
"""

import os
from typing import List

# API Settings
API_TITLE = "RAG API Service"
API_VERSION = "1.0.0"
API_DESCRIPTION = """
Production-ready RAG (Retrieval-Augmented Generation) API.

Features:
- 📡 Streaming responses
- 📄 Document ingestion
- 🔍 Semantic search
- 🔐 API key authentication
- ⏱️ Rate limiting
- 💾 Response caching
"""

HOST = os.getenv("HOST", "0.0.0.0")
PORT = int(os.getenv("PORT", 8000))

# CORS
CORS_ORIGINS = os.getenv("CORS_ORIGINS", "*").split(",")

# Authentication
API_KEYS = os.getenv("API_KEYS", "dev-key-123,test-key-456").split(",")

# Rate Limiting
RATE_LIMIT_REQUESTS = int(os.getenv("RATE_LIMIT_REQUESTS", 100))
RATE_LIMIT_WINDOW = int(os.getenv("RATE_LIMIT_WINDOW", 60))  # seconds

# Caching
CACHE_ENABLED = os.getenv("CACHE_ENABLED", "true").lower() == "true"
CACHE_TTL = int(os.getenv("CACHE_TTL", 3600))  # seconds (1 hour)

# RAG Settings
TOP_K_DOCUMENTS = int(os.getenv("TOP_K_DOCUMENTS", 3))
CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", 500))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", 50))

# Models
LLM_MODEL = os.getenv("LLM_MODEL", "llama3.2")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "nomic-embed-text")
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")

# Storage
VECTOR_STORE_PATH = os.getenv("VECTOR_STORE_PATH", "./data/vector_store")
DOCUMENTS_PATH = os.getenv("DOCUMENTS_PATH", "./data/documents")

# Logging
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
