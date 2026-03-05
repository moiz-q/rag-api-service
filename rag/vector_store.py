"""
Vector store for document storage and retrieval.
"""

import os
import pickle
import numpy as np
import faiss
from typing import List, Dict, Tuple
from datetime import datetime
import uuid

from rag.embeddings import get_embedding, cosine_similarity
from config import VECTOR_STORE_PATH, CHUNK_SIZE, CHUNK_OVERLAP


class VectorStore:
    """FAISS-based vector store for documents."""
    
    def __init__(self, dimension: int = 768):
        self.dimension = dimension
        self.index = faiss.IndexFlatIP(dimension)
        self.documents: List[Dict] = []
        self.metadata: List[Dict] = []
        
        os.makedirs(VECTOR_STORE_PATH, exist_ok=True)
        self.load()
    
    def chunk_text(self, text: str) -> List[str]:
        """Split text into chunks."""
        words = text.split()
        chunks = []
        
        for i in range(0, len(words), CHUNK_SIZE - CHUNK_OVERLAP):
            chunk = " ".join(words[i:i + CHUNK_SIZE])
            if chunk:
                chunks.append(chunk)
        
        return chunks
    
    def add_document(self, content: str, metadata: Dict = None) -> Dict:
        """Add a document to the vector store."""
        doc_id = f"doc_{uuid.uuid4().hex[:8]}"
        chunks = self.chunk_text(content)
        
        for i, chunk in enumerate(chunks):
            # Generate embedding
            embedding = get_embedding(chunk)
            
            # Ensure correct dimension
            if len(embedding) != self.dimension:
                if len(embedding) < self.dimension:
                    embedding = np.pad(embedding, (0, self.dimension - len(embedding)))
                else:
                    embedding = embedding[:self.dimension]
            
            # Add to FAISS
            self.index.add(np.array([embedding], dtype=np.float32))
            
            # Store document
            doc_data = {
                "id": f"{doc_id}_chunk_{i}",
                "document_id": doc_id,
                "content": chunk,
                "chunk_index": i,
                "created_at": datetime.now().isoformat()
            }
            self.documents.append(doc_data)
            
            # Store metadata
            meta = metadata or {}
            meta["document_id"] = doc_id
            meta["chunk_index"] = i
            self.metadata.append(meta)
        
        self.save()
        
        return {
            "document_id": doc_id,
            "chunks_created": len(chunks)
        }
    
    def search(self, query: str, k: int = 3) -> List[Dict]:
        """Search for similar documents."""
        if self.index.ntotal == 0:
            return []
        
        # Generate query embedding
        query_embedding = get_embedding(query)
        
        # Ensure correct dimension
        if len(query_embedding) != self.dimension:
            if len(query_embedding) < self.dimension:
                query_embedding = np.pad(query_embedding, (0, self.dimension - len(query_embedding)))
            else:
                query_embedding = query_embedding[:self.dimension]
        
        # Search
        k = min(k, self.index.ntotal)
        distances, indices = self.index.search(
            np.array([query_embedding], dtype=np.float32),
            k
        )
        
        # Build results
        results = []
        for dist, idx in zip(distances[0], indices[0]):
            if idx == -1:
                continue
            
            doc = self.documents[idx].copy()
            doc["score"] = float(dist)
            doc["metadata"] = self.metadata[idx]
            results.append(doc)
        
        return results
    
    def get_document_count(self) -> int:
        """Get total number of documents."""
        unique_docs = set(doc["document_id"] for doc in self.documents)
        return len(unique_docs)
    
    def list_documents(self) -> List[Dict]:
        """List all documents."""
        doc_map = {}
        
        for doc in self.documents:
            doc_id = doc["document_id"]
            if doc_id not in doc_map:
                doc_map[doc_id] = {
                    "id": doc_id,
                    "metadata": self.metadata[self.documents.index(doc)],
                    "chunks": 0,
                    "created_at": doc["created_at"]
                }
            doc_map[doc_id]["chunks"] += 1
        
        return list(doc_map.values())
    
    def delete_document(self, document_id: str):
        """Delete a document (simplified - doesn't remove from FAISS)."""
        # In production, rebuild index after deletion
        self.documents = [d for d in self.documents if d["document_id"] != document_id]
        self.save()
    
    def save(self):
        """Save vector store to disk."""
        index_path = os.path.join(VECTOR_STORE_PATH, "index.faiss")
        docs_path = os.path.join(VECTOR_STORE_PATH, "documents.pkl")
        meta_path = os.path.join(VECTOR_STORE_PATH, "metadata.pkl")
        
        faiss.write_index(self.index, index_path)
        
        with open(docs_path, 'wb') as f:
            pickle.dump(self.documents, f)
        
        with open(meta_path, 'wb') as f:
            pickle.dump(self.metadata, f)
    
    def load(self):
        """Load vector store from disk."""
        index_path = os.path.join(VECTOR_STORE_PATH, "index.faiss")
        docs_path = os.path.join(VECTOR_STORE_PATH, "documents.pkl")
        meta_path = os.path.join(VECTOR_STORE_PATH, "metadata.pkl")
        
        if os.path.exists(index_path):
            self.index = faiss.read_index(index_path)
        
        if os.path.exists(docs_path):
            with open(docs_path, 'rb') as f:
                self.documents = pickle.load(f)
        
        if os.path.exists(meta_path):
            with open(meta_path, 'rb') as f:
                self.metadata = pickle.load(f)
