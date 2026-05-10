# Architecture — Traveloop Adaptive Intelligence Engine

## System Overview

```
                        ┌─────────────────────────────────────┐
                        │   Traveloop AI Engine (FastAPI)      │
                        │                                       │
     ┌──────────────────│──────────────────────────────────────│──────────────────┐
     │                  │                                       │                  │
     ▼                  ▼                                       ▼                  │
[POST /personality] [POST /intelligence/analyze-trip]    [POST /summary]           │
     │                  │                                       │                  │
     ▼                  ▼                                       ▼                  │
PersonalityService  IntelligenceService                  SummaryService           │
     │                  │                                       │                  │
     │                  ▼                                       │                  │
     │         ┌────────────────────────────────────────────┐  │                  │
     │         │          OrchestrationEngine               │  │                  │
     │         │                                            │  │                  │
     │         │  ┌─────────────┐  ┌────────────────────┐  │  │                  │
     │         │  │  Budget     │  │  Adaptation        │  │  │                  │
     │         │  │  Engine     │  │  Engine            │  │  │                  │
     │         │  └─────────────┘  └────────────────────┘  │  │                  │
     │         │  ┌──────────────────────────────────────┐  │  │                  │
     │         │  │       Optimization Engine            │  │  │                  │
     │         │  └──────────────────────────────────────┘  │  │                  │
     │         │         (above 3 run in PARALLEL)           │  │                  │
     │         │                                            │  │                  │
     │         │  ┌─────────────────────────────────────┐  │  │                  │
     │         │  │      Recommendation Engine          │  │  │                  │
     │         │  └─────────────────────────────────────┘  │  │                  │
     │         │  ┌─────────────────────────────────────┐  │  │                  │
     │         │  │        Reasoning Engine             │  │  │                  │
     │         │  └─────────────────────────────────────┘  │  │                  │
     │         └────────────────────────────────────────────┘  │                  │
     │                         │                                │                  │
     └─────────────────────────┼────────────────────────────────┘                  │
                               ▼                                                   │
                    ┌──────────────────┐                                           │
                    │   AI Client      │                                           │
                    │  (ai_client.py)  │                                           │
                    └──────────────────┘                                           │
                         │         │                                               │
                         ▼         ▼                                               │
                      OpenAI     Gemini                                            │
```

## Processing Pipeline

```
Request Received
       │
       ▼
Route Handler (input validation via Pydantic)
       │
       ▼
Service Layer (logging, orchestration call)
       │
       ▼
OrchestrationEngine.analyze_trip()
       │
       ├──────────────────────────────────────────┐
       │                                          │
       ▼ [PARALLEL]                               │
BudgetEngine   AdaptationEngine   OptimizationEngine
       │               │                 │
       └───────────────┴─────────────────┘
                       │
                       ▼ [SEQUENTIAL]
               RecommendationEngine
                       │
                       ▼
               ReasoningEngine
                       │
                       ▼
           Trip Health Score Computation
                       │
                       ▼
       TripIntelligenceResponse (unified output)
```

## Module Responsibilities

| Module | Layer | Responsibility |
|--------|-------|----------------|
| `routes/` | API | HTTP request/response, input validation |
| `services/` | Service | Business logic orchestration |
| `engines/adaptive_engine/` | Engine | AI model calls, output parsing |
| `prompts/` | Prompts | All LLM prompt templates |
| `utils/ai_client.py` | Infra | Provider-agnostic AI abstraction |
| `models/` | Data | Pydantic types for I/O |
| `middleware/` | Infra | Error handling, request timing |
| `config/` | Config | Environment-based settings |

## AI Client Architecture

The `AIClient` class in `utils/ai_client.py` is the single integration point for all AI calls:

- **Provider switching**: Change `AI_PROVIDER` env var — no code changes
- **Retry logic**: Tenacity-powered exponential backoff
- **Timeout handling**: Configurable via `AI_TIMEOUT_SECONDS`
- **JSON enforcement**: Instructs models to return valid JSON only
- **Malformed recovery**: `parsers.py` extracts JSON from garbled responses

## Data Flow

```
PersonalityAnalysisRequest
    → PersonalityService
    → ai_client.generate_structured(personality_prompt)
    → PersonalityAnalysisResponse

TripIntelligenceRequest
    → IntelligenceService
    → OrchestrationEngine
    → [parallel: BudgetEngine + AdaptationEngine + OptimizationEngine]
    → RecommendationEngine (with budget context)
    → ReasoningEngine (with all prior outputs)
    → TripIntelligenceResponse (unified)
```
