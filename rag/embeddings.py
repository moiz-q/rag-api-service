"""
Embedding generation using Ollama.
"""

import requests
import numpy as np
from config import EMBEDDING_MODEL, OLLAMA_BASE_URL


def get_embedding(text: str) -> np.ndarray:
    """Generate embedding for text."""
    url = f"{OLLAMA_BASE_URL}/api/embed"
    
    payload = {
        "model": EMBEDDING_MODEL,
        "input": text
    }
    
    try:
        response = requests.post(url, json=payload, timeout=30)
        response.raise_for_status()
        
        embedding = np.array(response.json()["embeddings"][0], dtype=np.float32)
        
        # Normalize
        norm = np.linalg.norm(embedding)
        if norm > 0:
            embedding = embedding / norm
        
        return embedding
    
    except requests.exceptions.RequestException as e:
        raise Exception(f"Embedding generation failed: {e}")


def cosine_similarity(vec1: np.ndarray, vec2: np.ndarray) -> float:
    """Calculate cosine similarity between two vectors."""
    return float(np.dot(vec1, vec2))
