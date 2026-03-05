# Quick Start - RAG API Service

Get your RAG API running in 5 minutes!

## Prerequisites

1. **Install Ollama**
   - Download: https://ollama.com/download
   - Start: `ollama serve`

2. **Pull models**
   ```bash
   ollama pull llama3.2
   ollama pull nomic-embed-text
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

## 5-Minute Demo

### Step 1: Start the API

```bash
python main.py
```

Output:
```
╔══════════════════════════════════════════════════════════╗
║                  RAG API SERVICE                         ║
╠══════════════════════════════════════════════════════════╣
║  Version: 1.0.0                                          ║
║  Docs:    http://0.0.0.0:8000/docs                      ║
║  Health:  http://0.0.0.0:8000/health                    ║
╚══════════════════════════════════════════════════════════╝

INFO:     Started server process
INFO:     Uvicorn running on http://0.0.0.0:8000
```

### Step 2: View API Documentation

Open in browser: **http://localhost:8000/docs**

You'll see interactive Swagger UI!

### Step 3: Test with cURL

```bash
# Health check
curl http://localhost:8000/health

# Ingest a document
curl -X POST "http://localhost:8000/ingest" \
  -H "X-API-Key: dev-key-123" \
  -H "Content-Type: application/json" \
  -d '{
    "content": "Python is a high-level programming language created by Guido van Rossum.",
    "metadata": {"source": "python_docs"}
  }'

# Query
curl -X POST "http://localhost:8000/query" \
  -H "X-API-Key: dev-key-123" \
  -H "Content-Type: application/json" \
  -d '{"question": "What is Python?"}'

# Stream response
curl -N -X POST "http://localhost:8000/query/stream" \
  -H "X-API-Key: dev-key-123" \
  -H "Content-Type: application/json" \
  -d '{"question": "What is Python?"}'
```

### Step 4: Test with Python

```python
import requests

API_URL = "http://localhost:8000"
API_KEY = "dev-key-123"

headers = {
    "X-API-Key": API_KEY,
    "Content-Type": "application/json"
}

# Ingest
response = requests.post(
    f"{API_URL}/ingest",
    headers=headers,
    json={
        "content": "Python is a programming language.",
        "metadata": {"source": "docs"}
    }
)
print(response.json())

# Query
response = requests.post(
    f"{API_URL}/query",
    headers=headers,
    json={"question": "What is Python?"}
)
print(response.json()["answer"])
```

## Common Commands

```bash
# Start API
python main.py

# Start with custom port
PORT=8080 python main.py

# Start with Docker
docker-compose up -d

# View logs
docker-compose logs -f

# Stop
docker-compose down
```

## API Endpoints

### Health Check
```bash
curl http://localhost:8000/health
```

### Ingest Document
```bash
curl -X POST "http://localhost:8000/ingest" \
  -H "X-API-Key: dev-key-123" \
  -H "Content-Type: application/json" \
  -d '{"content": "Your document here"}'
```

### Query (Standard)
```bash
curl -X POST "http://localhost:8000/query" \
  -H "X-API-Key: dev-key-123" \
  -H "Content-Type: application/json" \
  -d '{"question": "Your question?"}'
```

### Query (Streaming)
```bash
curl -N -X POST "http://localhost:8000/query/stream" \
  -H "X-API-Key: dev-key-123" \
  -H "Content-Type: application/json" \
  -d '{"question": "Your question?"}'
```

### List Documents
```bash
curl -H "X-API-Key: dev-key-123" \
  http://localhost:8000/documents
```

### Metrics
```bash
curl -H "X-API-Key: dev-key-123" \
  http://localhost:8000/metrics
```

## Configuration

Edit `config.py` or use environment variables:

```bash
# .env file
API_KEYS=your-secret-key
RATE_LIMIT_REQUESTS=1000
CACHE_TTL=7200
```

## Docker Deployment

```bash
# Build
docker build -t rag-api-service .

# Run
docker run -p 8000:8000 rag-api-service

# Or use docker-compose
docker-compose up -d
```

## Troubleshooting

**"Connection refused"**
- Start Ollama: `ollama serve`
- Check port 8000 is available

**"Unauthorized"**
- Include `X-API-Key` header
- Use valid API key (default: `dev-key-123`)

**"Rate limit exceeded"**
- Wait 60 seconds
- Use different API key
- Increase limit in config

**Slow responses**
- First query is slow (model loading)
- Enable caching for repeated queries
- Reduce `top_k` documents

## Next Steps

1. Read `README.md` for full documentation
2. Check `PROJECT_SUMMARY.md` for architecture
3. Customize `config.py` for your needs
4. Deploy to production (see README)
5. Build client applications

## Key Features

- ✅ FastAPI (async, fast, auto-documented)
- ✅ Streaming responses (real-time)
- ✅ Authentication (API keys)
- ✅ Rate limiting (prevent abuse)
- ✅ Caching (faster repeated queries)
- ✅ Docker support (easy deployment)

Your RAG system is now an API! 🚀
