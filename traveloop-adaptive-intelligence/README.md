# Traveloop Adaptive Intelligence Engine

> **A plug-and-play AI intelligence microservice for the Traveloop travel platform.**

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.111-green.svg)](https://fastapi.tiangolo.com)
[![OpenAI/Gemini](https://img.shields.io/badge/AI-OpenAI%20%7C%20Gemini-orange.svg)](#)

---

## What Is This?

This repository is the **AI intelligence layer** for the Traveloop travel planning platform. It is designed to be a self-contained microservice that can:

- Run independently as a standalone API
- Be merged into the main Traveloop backend with minimal friction
- Be deployed as a Docker container
- Be integrated by any frontend via REST APIs

---

## Core Capabilities

| Engine | What It Does |
|--------|-------------|
| 🎯 Recommendation Engine | Personalized activity/destination recommendations with confidence scores |
| 💰 Budget Intelligence | Detects financial risks, suggests optimizations |
| 🔄 Adaptation Engine | Dynamically adjusts itineraries for disruptions & weather |
| 🗺️ Optimization Engine | Route, timing, and cost efficiency improvements |
| 🧠 Reasoning Engine | Human-readable explanations for all AI decisions |

---

## Quick Start

### 1. Clone & Setup

```bash
git clone <repo-url>
cd traveloop-adaptive-intelligence
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # Mac/Linux
pip install -r requirements.txt
```

### 2. Configure Environment

```bash
cp .env.example .env
# Edit .env and add your API key
```

Minimum required in `.env`:
```
AI_PROVIDER=openai
OPENAI_API_KEY=sk-...
```

### 3. Run the Server

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 4. Open Swagger Docs

```
http://localhost:8000/docs
```

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/v1/personality/analyze` | Classify travel personality |
| `POST` | `/api/v1/intelligence/analyze-trip` | Full AI trip intelligence |
| `POST` | `/api/v1/summary/generate` | Generate trip summary |
| `GET`  | `/health` | Service health check |

---

## Project Structure

```
traveloop-adaptive-intelligence/
├── app/
│   ├── main.py                    ← FastAPI app entry point
│   ├── routes/                    ← API route handlers
│   ├── services/                  ← Business logic layer
│   ├── engines/adaptive_engine/   ← AI engine modules
│   ├── prompts/                   ← All LLM prompts (centralized)
│   ├── models/                    ← Pydantic request/response models
│   ├── utils/                     ← Shared utilities (AI client, logger, etc.)
│   ├── middleware/                 ← Error handling middleware
│   ├── config/                    ← Settings configuration
│   └── constants/                 ← App-wide constants
├── docs/                          ← Full documentation
├── examples/                      ← Sample requests, Postman collection
├── tests/                         ← Test suite
├── .env.example                   ← Environment variable template
├── requirements.txt
├── dockerfile
└── docker-compose.yml
```

---

## Docker

```bash
# Build and start
docker-compose up --build

# Environment variables are loaded from .env
```

---

## Teammate Integration

See [`docs/merge-instructions.md`](docs/merge-instructions.md) for step-by-step merge guidance.

For AI assistant integration helpers, see [`docs/TEAM_INTEGRATION_PROMPT.md`](docs/TEAM_INTEGRATION_PROMPT.md).

---

## AI Provider

Switch between OpenAI and Gemini by changing one env var:

```env
AI_PROVIDER=openai   # or "gemini"
```

No code changes required.

---

## Documentation

| Document | Description |
|----------|-------------|
| [Architecture](docs/architecture.md) | System design and engine architecture |
| [Feature Overview](docs/feature-overview.md) | All features explained |
| [API Documentation](docs/api-documentation.md) | Complete API reference |
| [Integration Guide](docs/integration-guide.md) | How to integrate with the main backend |
| [Merge Instructions](docs/merge-instructions.md) | Safe module merging guide |
| [Team Integration Prompt](docs/TEAM_INTEGRATION_PROMPT.md) | AI assistant integration guide |
| [Deployment Guide](docs/deployment-guide.md) | Production deployment instructions |
