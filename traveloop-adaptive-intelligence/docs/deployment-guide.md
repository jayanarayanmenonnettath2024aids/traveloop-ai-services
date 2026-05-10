# Deployment Guide — Traveloop AI Engine

## Local Development

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Set up environment
cp .env.example .env
# Edit .env with your API keys

# 3. Run with hot reload
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# 4. Open Swagger docs
# http://localhost:8000/docs
```

## Docker Deployment

```bash
# Build and run
docker-compose up --build

# Run in background
docker-compose up -d --build

# Stop
docker-compose down
```

## Production with Gunicorn

```bash
pip install gunicorn
gunicorn app.main:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000 \
  --timeout 120
```

## Environment Variables for Production

```env
APP_ENV=production
APP_DEBUG=false
AI_PROVIDER=openai
OPENAI_API_KEY=sk-...
AI_TIMEOUT_SECONDS=90
LOG_FORMAT=json
LOG_LEVEL=WARNING
CORS_ORIGINS=https://yourdomain.com
```

## Health Check Endpoint

Use `/health` for load balancer health checks:
```
GET http://your-host:8000/health
```
Returns `200 OK` when service is healthy.

## Scaling

- The service is **stateless** — safe to run multiple replicas
- AI calls are async — handles concurrent requests efficiently
- Increase `--workers` in Gunicorn for higher throughput
