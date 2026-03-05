"""
RAG Engine - Core RAG implementation with streaming support.
"""

import requests
import json
from typing import List, Dict, AsyncGenerator
from rag.vector_store import VectorStore
from config import LLM_MODEL, OLLAMA_BASE_URL, TOP_K_DOCUMENTS


class RAGEngine:
    """RAG engine with streaming support."""
    
    def __init__(self):
        self.vector_store = None
        self.initialized = False
    
    async def initialize(self):
        """Initialize the RAG engine."""
        self.vector_store = VectorStore()
        self.initialized = True
    
    async def cleanup(self):
        """Cleanup resources."""
        if self.vector_store:
            self.vector_store.save()
    
    def get_document_count(self) -> int:
        """Get number of indexed documents."""
        if not self.vector_store:
            return 0
        return self.vector_store.get_document_count()
    
    async def ingest_document(self, content: str, metadata: Dict = None) -> Dict:
        """Ingest a document into the knowledge base."""
        if not self.initialized:
            raise Exception("RAG engine not initialized")
        
        result = self.vector_store.add_document(content, metadata)
        return result
    
    async def query(self, question: str, top_k: int = TOP_K_DOCUMENTS) -> Dict:
        """Query the RAG system."""
        if not self.initialized:
            raise Exception("RAG engine not initialized")
        
        # Retrieve relevant documents
        sources = self.vector_store.search(question, k=top_k)
        
        # Build context
        context_parts = [doc["content"] for doc in sources]
        context = "\n\n".join(context_parts)
        
        # Generate answer
        prompt = f"""Answer the question based on the context below. Be concise and accurate.

Context:
{context}

Question: {question}

Answer:"""
        
        answer = self._call_llm(prompt)
        
        return {
            "answer": answer,
            "sources": sources
        }
    
    async def query_stream(self, question: str, top_k: int = TOP_K_DOCUMENTS) -> AsyncGenerator:
        """Query the RAG system with streaming response."""
        if not self.initialized:
            raise Exception("RAG engine not initialized")
        
        # Retrieve relevant documents
        sources = self.vector_store.search(question, k=top_k)
        
        # Build context
        context_parts = [doc["content"] for doc in sources]
        context = "\n\n".join(context_parts)
        
        # Generate answer with streaming
        prompt = f"""Answer the question based on the context below. Be concise and accurate.

Context:
{context}

Question: {question}

Answer:"""
        
        # Stream tokens
        async for token in self._call_llm_stream(prompt):
            yield {"token": token}
        
        # Send sources when done
        yield {"done": True, "sources": sources}
    
    def _call_llm(self, prompt: str) -> str:
        """Call LLM (non-streaming)."""
        url = f"{OLLAMA_BASE_URL}/api/generate"
        
        payload = {
            "model": LLM_MODEL,
            "prompt": prompt,
            "temperature": 0.0,
            "stream": False
        }
        
        try:
            response = requests.post(url, json=payload, timeout=120)
            response.raise_for_status()
            return response.json()["response"].strip()
        except Exception as e:
            raise Exception(f"LLM call failed: {e}")
    
    async def _call_llm_stream(self, prompt: str) -> AsyncGenerator:
        """Call LLM with streaming."""
        url = f"{OLLAMA_BASE_URL}/api/generate"
        
        payload = {
            "model": LLM_MODEL,
            "prompt": prompt,
            "temperature": 0.0,
            "stream": True
        }
        
        try:
            response = requests.post(url, json=payload, stream=True, timeout=120)
            response.raise_for_status()
            
            for line in response.iter_lines():
                if line:
                    data = json.loads(line)
                    if "response" in data:
                        yield data["response"]
                    if data.get("done", False):
                        break
        
        except Exception as e:
            raise Exception(f"LLM streaming failed: {e}")
    
    def list_documents(self) -> List[Dict]:
        """List all documents."""
        if not self.vector_store:
            return []
        return self.vector_store.list_documents()
    
    async def delete_document(self, document_id: str):
        """Delete a document."""
        if not self.vector_store:
            raise Exception("Vector store not initialized")
        self.vector_store.delete_document(document_id)
