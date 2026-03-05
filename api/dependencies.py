"""
API dependencies: authentication, rate limiting, etc.
"""

import time
from fastapi import Header, HTTPException, Request
from typing import Dict
from collections import defaultdict
from config import API_KEYS, RATE_LIMIT_REQUESTS, RATE_LIMIT_WINDOW


# Rate limiting storage (in-memory, use Redis in production)
rate_limit_storage: Dict[str, list] = defaultdict(list)


async def verify_api_key(x_api_key: str = Header(..., description="API Key for authentication")):
    """Verify API key authentication."""
    if x_api_key not in API_KEYS:
        raise HTTPException(
            status_code=401,
            detail="Invalid API key",
            headers={"WWW-Authenticate": "ApiKey"}
        )
    return x_api_key


async def check_rate_limit(request: Request, api_key: str = Header(..., alias="X-API-Key")):
    """Check rate limiting for API key."""
    current_time = time.time()
    
    # Clean old requests
    rate_limit_storage[api_key] = [
        req_time for req_time in rate_limit_storage[api_key]
        if current_time - req_time < RATE_LIMIT_WINDOW
    ]
    
    # Check limit
    if len(rate_limit_storage[api_key]) >= RATE_LIMIT_REQUESTS:
        reset_time = int(rate_limit_storage[api_key][0] + RATE_LIMIT_WINDOW)
        raise HTTPException(
            status_code=429,
            detail=f"Rate limit exceeded. Try again in {reset_time - int(current_time)} seconds.",
            headers={
                "X-RateLimit-Limit": str(RATE_LIMIT_REQUESTS),
                "X-RateLimit-Remaining": "0",
                "X-RateLimit-Reset": str(reset_time),
                "Retry-After": str(reset_time - int(current_time))
            }
        )
    
    # Add current request
    rate_limit_storage[api_key].append(current_time)
    
    # Add rate limit headers to response
    remaining = RATE_LIMIT_REQUESTS - len(rate_limit_storage[api_key])
    request.state.rate_limit_headers = {
        "X-RateLimit-Limit": str(RATE_LIMIT_REQUESTS),
        "X-RateLimit-Remaining": str(remaining),
        "X-RateLimit-Reset": str(int(current_time + RATE_LIMIT_WINDOW))
    }
    
    return api_key


def get_rag_engine():
    """Dependency to get RAG engine instance."""
    from main import rag_engine
    if rag_engine is None:
        raise HTTPException(status_code=503, detail="RAG engine not initialized")
    return rag_engine
