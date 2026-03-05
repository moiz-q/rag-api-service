# RAG API Service

Goal: Ship a production-ready RAG system as an API that others can use.

Build a FastAPI backend with streaming responses, document ingestion, query endpoints, authentication, rate limiting, and caching. Learn how to deploy RAG systems for real-world use.

**Uses Ollama** - completely free, runs locally!

## What is This?

A production-ready REST API for RAG (Retrieval-Augmented Generation) systems. Instead of running RAG locally, expose it as a service that anyone can use via HTTP requests.

**Key features:**
- 🚀 FastAPI backend (async, fast, auto-documented)
- 📡 Streaming responses (real-time token generation)
- 📄 Document ingestion endpoint
- 🔍 Query endpoint with RAG
- 🔐 API key authentication
- ⏱️ Rate limiting (prevent abuse)
- 💾 Response caching (faster repeated queries)
- 📊 Health checks and metrics

## Why Build an API?

### Without API (Local Only)

```python
# Everyone needs to:
# 1. Install Python
# 2. Install dependencies
# 3. Download models
# 4. Run code locally
# 5. Understand the codebase

answer = rag_system.query("What is Python?")
```

### With API (Production Ready)

```bash
# Anyone can use it with just curl:
curl -X POST "http://localhost:8000/query" \
  -H "X-API-Key: your-api-key" \
  -H "Content-Type: application/json" \
  -d '{"question": "What is Python?"}'
```

**Benefits:**
- ✅ No installation required
- ✅ Works from any language (Python, JS, Go, etc.)
- ✅ Centralized updates
- ✅ Scalable (add more servers)
- ✅ Secure (authentication, rate limiting)
- ✅ Monitored (logs, metrics)

## Quick Start

### 1. Setup

```bash
# Install dependencies
pip install -r requirements.txt

# Make sure Ollama is running
ollama serve

# Pull models
ollama pull llama3.2
ollama pull nomic-embed-text
```

### 2. Start the API

```bash
python main.py
```

Output:
```
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8000
```

### 3. View API Documentation

Open in browser: http://localhost:8000/docs

You'll see interactive Swagger UI with all endpoints!

### 4. Test the API

```bash
# Health check
curl http://localhost:8000/health

# Ingest a document
curl -X POST "http://localhost:8000/ingest" \
  -H "X-API-Key: dev-key-123" \
  -H "Content-Type: application/json" \
  -d '{
    "content": "Python is a high-level programming language.",
    "metadata": {"source": "python_docs"}
  }'

# Query the RAG system
curl -X POST "http://localhost:8000/query" \
  -H "X-API-Key: dev-key-123" \
  -H "Content-Type: application/json" \
  -d '{"question": "What is Python?"}'

# Stream response
curl -X POST "http://localhost:8000/query/stream" \
  -H "X-API-Key: dev-key-123" \
  -H "Content-Type: application/json" \
  -d '{"question": "What is Python?"}'
```

## API Endpoints

### Health Check

```http
GET /health
```

Returns server status and model availability.

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2024-01-15T10:30:00",
  "models": {
    "llm": "llama3.2",
    "embedding": "nomic-embed-text"
  },
  "documents_indexed": 42
}
```

### Ingest Document

```http
POST /ingest
```

Add documents to the knowledge base.

**Request:**
```json
{
  "content": "Your document content here",
  "metadata": {
    "source": "document_name",
    "author": "optional",
    "date": "optional"
  }
}
```

**Response:**
```json
{
  "success": true,
  "document_id": "doc_abc123",
  "chunks_created": 3,
  "message": "Document ingested successfully"
}
```

### Query (Standard)

```http
POST /query
```

Query the RAG system and get a complete response.

**Request:**
```json
{
  "question": "What is Python?",
  "top_k": 3,
  "include_sources": true
}
```

**Response:**
```json
{
  "answer": "Python is a high-level programming language...",
  "sources": [
    {
      "content": "Python is a high-level...",
      "metadata": {"source": "python_docs"},
      "relevance_score": 0.95
    }
  ],
  "response_time_ms": 1234
}
```

### Query (Streaming)

```http
POST /query/stream
```

Stream the response token by token (real-time generation).

**Request:**
```json
{
  "question": "What is Python?",
  "top_k": 3
}
```

**Response:** (Server-Sent Events)
```
data: {"token": "Python"}
data: {"token": " is"}
data: {"token": " a"}
data: {"token": " high-level"}
...
data: {"done": true, "sources": [...]}
```

### List Documents

```http
GET /documents
```

List all ingested documents.

**Response:**
```json
{
  "documents": [
    {
      "id": "doc_abc123",
      "metadata": {"source": "python_docs"},
      "chunks": 3,
      "created_at": "2024-01-15T10:00:00"
    }
  ],
  "total": 1
}
```

### Delete Document

```http
DELETE /documents/{document_id}
```

Remove a document from the knowledge base.

**Response:**
```json
{
  "success": true,
  "message": "Document deleted successfully"
}
```

## Authentication

All endpoints (except `/health` and `/docs`) require an API key.

**Header:**
```
X-API-Key: your-api-key
```

**Default API keys** (for development):
- `dev-key-123` - Development key
- `test-key-456` - Testing key

**Production:** Generate secure keys and store in environment variables.

```python
# In config.py
API_KEYS = os.getenv("API_KEYS", "").split(",")
```

## Rate Limiting

Prevent abuse with rate limiting:

- **Default:** 100 requests per minute per API key
- **Configurable** in `config.py`

**Response when rate limited:**
```json
{
  "detail": "Rate limit exceeded. Try again in 60 seconds."
}
```

**Headers:**
```
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 95
X-RateLimit-Reset: 1642248000
```

## Caching

Responses are cached to improve performance:

- **Cache duration:** 1 hour (configurable)
- **Cache key:** Hash of (question + top_k)
- **Cache hit:** Response in <10ms
- **Cache miss:** Full RAG pipeline

**Cache headers:**
```
X-Cache-Status: HIT  # or MISS
X-Cache-Age: 123     # seconds since cached
```

## Project Structure

```
rag-api-service/
├── main.py                  # FastAPI application
├── api/
│   ├── routes.py           # API endpoints
│   ├── models.py           # Pydantic models
│   └── dependencies.py     # Auth, rate limiting
├── rag/
│   ├── engine.py           # RAG implementation
│   ├── vector_store.py     # Vector storage
│   └── embeddings.py       # Embedding generation
├── config.py               # Configuration
├── requirements.txt        # Dependencies
├── Dockerfile             # Docker container
├── docker-compose.yml     # Docker Compose
└── README.md
```

## Configuration

Edit `config.py` to customize:

```python
# API Settings
API_TITLE = "RAG API Service"
API_VERSION = "1.0.0"
HOST = "0.0.0.0"
PORT = 8000

# Authentication
API_KEYS = ["dev-key-123", "test-key-456"]

# Rate Limiting
RATE_LIMIT_REQUESTS = 100  # requests
RATE_LIMIT_WINDOW = 60     # seconds

# Caching
CACHE_ENABLED = True
CACHE_TTL = 3600  # seconds (1 hour)

# RAG Settings
TOP_K_DOCUMENTS = 3
CHUNK_SIZE = 500
CHUNK_OVERLAP = 50

# Models
LLM_MODEL = "llama3.2"
EMBEDDING_MODEL = "nomic-embed-text"
```

## Docker Deployment

### Build and Run

```bash
# Build image
docker build -t rag-api-service .

# Run container
docker run -p 8000:8000 rag-api-service
```

### Docker Compose

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

## Client Examples

### Python

```python
import requests

API_URL = "http://localhost:8000"
API_KEY = "dev-key-123"

headers = {
    "X-API-Key": API_KEY,
    "Content-Type": "application/json"
}

# Query
response = requests.post(
    f"{API_URL}/query",
    headers=headers,
    json={"question": "What is Python?"}
)

print(response.json()["answer"])

# Stream
response = requests.post(
    f"{API_URL}/query/stream",
    headers=headers,
    json={"question": "What is Python?"},
    stream=True
)

for line in response.iter_lines():
    if line:
        print(line.decode())
```

### JavaScript

```javascript
const API_URL = "http://localhost:8000";
const API_KEY = "dev-key-123";

// Query
async function query(question) {
  const response = await fetch(`${API_URL}/query`, {
    method: "POST",
    headers: {
      "X-API-Key": API_KEY,
      "Content-Type": "application/json"
    },
    body: JSON.stringify({ question })
  });
  
  const data = await response.json();
  return data.answer;
}

// Stream
async function queryStream(question) {
  const response = await fetch(`${API_URL}/query/stream`, {
    method: "POST",
    headers: {
      "X-API-Key": API_KEY,
      "Content-Type": "application/json"
    },
    body: JSON.stringify({ question })
  });
  
  const reader = response.body.getReader();
  const decoder = new TextDecoder();
  
  while (true) {
    const { done, value } = await reader.read();
    if (done) break;
    
    const chunk = decoder.decode(value);
    console.log(chunk);
  }
}
```

### cURL

```bash
# Query
curl -X POST "http://localhost:8000/query" \
  -H "X-API-Key: dev-key-123" \
  -H "Content-Type: application/json" \
  -d '{"question": "What is Python?"}'

# Stream
curl -N -X POST "http://localhost:8000/query/stream" \
  -H "X-API-Key: dev-key-123" \
  -H "Content-Type: application/json" \
  -d '{"question": "What is Python?"}'
```

## Monitoring

### Metrics Endpoint

```http
GET /metrics
```

Returns API usage statistics:

```json
{
  "total_requests": 1234,
  "total_queries": 567,
  "total_ingestions": 89,
  "cache_hit_rate": 0.45,
  "average_response_time_ms": 234,
  "uptime_seconds": 86400
}
```

### Logs

Structured logging with timestamps:

```
2024-01-15 10:30:00 INFO     [main] Starting RAG API Service
2024-01-15 10:30:01 INFO     [rag] Loaded 42 documents
2024-01-15 10:30:05 INFO     [api] Query received: "What is Python?"
2024-01-15 10:30:06 INFO     [api] Response sent (1234ms)
```

## Production Deployment

### Environment Variables

```bash
# .env file
API_KEYS=prod-key-abc,prod-key-xyz
RATE_LIMIT_REQUESTS=1000
CACHE_TTL=7200
LOG_LEVEL=INFO
```

### HTTPS

Use a reverse proxy (nginx, Caddy) for HTTPS:

```nginx
server {
    listen 443 ssl;
    server_name api.example.com;
    
    ssl_certificate /path/to/cert.pem;
    ssl_certificate_key /path/to/key.pem;
    
    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

### Scaling

Run multiple instances behind a load balancer:

```bash
# Start 4 workers
uvicorn main:app --workers 4 --host 0.0.0.0 --port 8000
```

Or use Docker Compose with replicas:

```yaml
services:
  api:
    image: rag-api-service
    deploy:
      replicas: 4
```

## Security Best Practices

1. **Use strong API keys** - Generate with `secrets.token_urlsafe(32)`
2. **Enable HTTPS** - Never send API keys over HTTP
3. **Rate limiting** - Prevent abuse
4. **Input validation** - Sanitize all inputs
5. **CORS** - Configure allowed origins
6. **Logging** - Monitor for suspicious activity
7. **Updates** - Keep dependencies updated

## Performance Optimization

### 1. Caching

```python
# Cache responses for 1 hour
@cache(ttl=3600)
def query_rag(question: str):
    return rag_engine.query(question)
```

### 2. Async Operations

```python
# Use async for I/O operations
async def query_endpoint(question: str):
    answer = await rag_engine.query_async(question)
    return answer
```

### 3. Connection Pooling

```python
# Reuse HTTP connections
session = requests.Session()
```

### 4. Batch Processing

```python
# Process multiple queries together
answers = await rag_engine.query_batch(questions)
```

## Troubleshooting

**"Connection refused"**
- Start Ollama: `ollama serve`
- Check port 8000 is available

**"Unauthorized"**
- Include `X-API-Key` header
- Check API key is valid

**"Rate limit exceeded"**
- Wait for rate limit window to reset
- Use different API key
- Increase rate limit in config

**Slow responses**
- Enable caching
- Reduce `top_k` documents
- Use faster models
- Add more workers

## Done When

- ✅ API is running and accessible
- ✅ Someone else can query it via HTTP
- ✅ Streaming responses work
- ✅ Authentication is enforced
- ✅ Rate limiting prevents abuse
- ✅ Responses are cached
- ✅ API is documented (Swagger UI)
- ✅ Ready for production deployment

## Why This Matters

**Local scripts:**
- ❌ Hard to share
- ❌ Requires setup
- ❌ Not scalable
- ❌ No access control

**API service:**
- ✅ Easy to share (just a URL)
- ✅ No setup required
- ✅ Scalable (add servers)
- ✅ Secure (auth, rate limits)
- ✅ Monitored (logs, metrics)
- ✅ Production-ready

## Next Steps

After mastering this:
- Deploy to cloud (AWS, GCP, Azure)
- Add user management
- Implement usage billing
- Add WebSocket support
- Build admin dashboard
- Add A/B testing
- Implement blue-green deployment

## Real-World Applications

**Internal tools:**
- Company knowledge base API
- Document search service
- Q&A system for teams

**External products:**
- SaaS RAG platform
- API marketplace offering
- White-label solution

**Integration:**
- Slack bot backend
- Website chatbot API
- Mobile app backend

Ship your RAG system to the world! 🚀

## Key Takeaways

1. **APIs enable sharing** - Anyone can use your RAG system
2. **FastAPI is powerful** - Async, fast, auto-documented
3. **Streaming improves UX** - Real-time responses feel faster
4. **Security is essential** - Auth, rate limiting, validation
5. **Caching improves performance** - Repeated queries are instant
6. **Monitoring is critical** - Know what's happening
7. **Docker simplifies deployment** - Consistent environments

From local script to production API! 🎉
