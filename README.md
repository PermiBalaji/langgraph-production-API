# Production LLM Chat API with LangGraph

A production-style LLM chat API built with **FastAPI and LangGraph**, designed with reliability, security, performance, observability, and deployment in mind.

The application provides a stateful LangGraph-based LLM workflow with **model fallback, retry handling, prompt-injection protection, PII masking, response caching, rate limiting, structured logging, metrics, and LangSmith tracing**.

The service is containerized with Docker and deployed on **Render**.

---

## 🚀 Features

### 🤖 LLM & Agent Orchestration

- LangGraph-based stateful agent workflow
- Primary LLM with fallback model handling
- Retry and graceful failure handling
- Configurable model selection through environment variables
- LangSmith tracing for agent execution

### 🔐 LLM Security

- Prompt-injection detection
- Input sanitization
- PII detection and masking
  - Email
  - Phone numbers
  - SSN
  - Credit card numbers
- Output validation
- Detection of potentially sensitive or harmful output
- Per-client API rate limiting

### ⚡ Performance

- In-memory response caching
- SHA-256 based cache keys
- Case-insensitive query normalization
- Configurable TTL-based cache expiration
- Cache hit/miss statistics
- Avoids unnecessary repeated LLM calls

### 📊 Observability

- Structured JSON logging
- Request latency tracking
- Error tracking
- Cache hit-rate monitoring
- Input/output token estimation
- LangSmith distributed tracing
- Health-check endpoint

### 🐳 Deployment

- Dockerized application
- Non-root Docker user
- Docker health checks
- Environment-based configuration
- Render deployment
- Render Infrastructure as Code using `render.yml`
- Automatic deployment configuration

---

# 🏗️ Architecture

```text
                         ┌─────────────────────┐
                         │       Client        │
                         │  REST API Request   │
                         └──────────┬──────────┘
                                    │
                                    ▼
                         ┌─────────────────────┐
                         │     FastAPI API     │
                         │      /chat          │
                         └──────────┬──────────┘
                                    │
                                    ▼
                    ┌───────────────────────────────┐
                    │       Rate Limiting           │
                    │          SlowAPI              │
                    └───────────────┬───────────────┘
                                    │
                                    ▼
                    ┌───────────────────────────────┐
                    │       Security Pipeline       │
                    │                               │
                    │ • Prompt Injection Detection  │
                    │ • Input Sanitization           │
                    │ • PII Detection & Masking      │
                    └───────────────┬───────────────┘
                                    │
                                    ▼
                    ┌───────────────────────────────┐
                    │       Response Cache           │
                    │                               │
                    │ SHA-256 Key + TTL              │
                    └───────────────┬───────────────┘
                                    │
                         Cache Hit  │  Cache Miss
                              ┌─────┴─────┐
                              │           │
                              ▼           ▼
                         ┌────────┐   ┌───────────────────┐
                         │ Return │   │    LangGraph      │
                         │ Cached │   │      Agent        │
                         │Response│   └─────────┬─────────┘
                         └────────┘             │
                                               ▼
                                    ┌─────────────────────┐
                                    │    Primary LLM      │
                                    │       Groq          │
                                    └──────────┬──────────┘
                                               │
                                      Failure  │
                                               ▼
                                    ┌─────────────────────┐
                                    │    Fallback LLM     │
                                    │       Groq          │
                                    └──────────┬──────────┘
                                               │
                                      Failure  │
                                               ▼
                                    ┌─────────────────────┐
                                    │  Graceful Error     │
                                    │      Handler        │
                                    └──────────┬──────────┘
                                               │
                                               ▼
                                    ┌─────────────────────┐
                                    │   Output Security   │
                                    │ PII + Output Check  │
                                    └──────────┬──────────┘
                                               │
                                               ▼
                                    ┌─────────────────────┐
                                    │ Cache + Metrics +   │
                                    │ Structured Logging  │
                                    └──────────┬──────────┘
                                               │
                                               ▼
                                    ┌─────────────────────┐
                                    │    API Response     │
                                    └─────────────────────┘
