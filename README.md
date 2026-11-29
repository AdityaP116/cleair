<div align="center">

# CLEAIR

**Clearer Air. Smarter Living.**

An AI-powered environmental intelligence platform for individuals, families, communities, and institutions.

[![Live Frontend](https://img.shields.io/badge/Frontend-Netlify-00C7B7?style=flat-square&logo=netlify&logoColor=white)](https://cle-air.netlify.app)
[![Live API](https://img.shields.io/badge/API-Render-46E3B7?style=flat-square&logo=render&logoColor=14251F)](https://cleair.onrender.com/docs)
[![Python](https://img.shields.io/badge/Python-3.11-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110+-009688?style=flat-square&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2.x-D71F00?style=flat-square)](https://www.sqlalchemy.org/)
[![Redis](https://img.shields.io/badge/Redis-Distributed_Cache-DC382D?style=flat-square&logo=redis&logoColor=white)](https://redis.io/)

[Live App](https://cle-air.netlify.app) · [API Docs](https://cleair.onrender.com/docs) · [Health Check](https://cleair.onrender.com/v1/health) · [Readiness](https://cleair.onrender.com/v1/ready)

</div>

---

## Overview

CLEAIR transforms real-time air-quality data into actionable decisions across two product dimensions:

`DISCOVER` → `UNDERSTAND` → `DECIDE` → `ACT` → `MEASURE`

| Dimension | Target Users | Core Capabilities |
| :--- | :--- | :--- |
| **B2C Intelligence** | Individuals, families, communities | 5-step onboarding, live AQI dashboard, hourly forecasts, AI assistant, daily routines, indoor guidance, sustainability impact calculator |
| **B2B Operations** | Schools, campuses, facilities | Multi-tenant org/site/zone hierarchy, RBAC (`ADMIN`, `FACILITY_STAFF`, `VIEWER`), 256-bit IoT sensor auth, idempotent telemetry, alert rules, work orders, CSV/JSON compliance reports |

---

## Tech Stack

- **Backend**: Python 3.11, FastAPI, SQLAlchemy 2.x, Pydantic Settings, Uvicorn
- **Databases & Caching**: SQLite (local dev), PostgreSQL with connection pooling (production), Redis (distributed rate limiting & 15-minute air-quality cache)
- **Frontend**: Vanilla ES6 JavaScript, Tailwind CSS (CDN), custom CSS design tokens (`apps/web/`)
- **External Integrations**: Open-Meteo Air Quality & Weather APIs, optional Google Gemini (`LLM_API_KEY`) with deterministic fallback
- **Testing & Load**: `pytest`, `httpx` TestClient, Locust (`backend/tests/locustfile.py`)

---

## Repository Structure

```text
cleair/
├── apps/
│   ├── web/                 # Vanilla ES6 frontend, design tokens, SEO & PWA assets
│   └── api/                 # Legacy B2C test suite
├── backend/
│   ├── app/
│   │   ├── api/routes/      # B2C & B2B FastAPI routers
│   │   ├── core/            # RBAC, Redis client, security utilities
│   │   ├── db/              # SQLAlchemy engine, pooling, health checks
│   │   └── modules/         # Air quality, safety rules, AI orchestrator
│   ├── tests/               # Backend, RBAC, resilience & Locust load tests
│   └── requirements.txt
├── docs/                    # Architecture, Redis, load & resilience reports
├── Dockerfile               # Production container for FastAPI backend
├── netlify.toml             # Static frontend & SPA routing configuration
└── .env.example             # Environment variable template
```

---

## Quick Start

### 1. Environment Setup

```bash
cp .env.example .env
```

Configure `.env` with your local or production values (`SECRET_KEY`, `DATABASE_URL`, `REDIS_URL`, `LLM_API_KEY`). Never commit `.env`.

### 2. Run Locally

```bash
pip install -r backend/requirements.txt

# Windows (PowerShell)
$env:PYTHONPATH="backend"
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

- App & Landing Page: `http://127.0.0.1:8000`
- Interactive API Docs: `http://127.0.0.1:8000/docs`

### 3. Run with Docker

```bash
docker build -t cleair .
docker run -p 8000:8000 --env-file .env cleair
```

---

## Testing & Verification

```bash
# Backend, RBAC, production, and resilience tests (78 tests)
$env:PYTHONPATH="backend"; python -m pytest backend/tests -q

# Legacy B2C suite (11 tests)
$env:PYTHONPATH="apps/api"; python -m pytest apps/api/app/tests -q

# Load testing with Locust
locust -f backend/tests/locustfile.py --host=http://127.0.0.1:8000
```

---

## Security & Reliability

- **RBAC & Tenant Isolation**: Centralized `require_institutional_role` enforcement and cross-tenant isolation across organizations, sites, sensors, alerts, work orders, and reports.
- **Distributed Rate Limiting & Caching**: Atomic Redis `INCR`/`EXPIRE` rate limiting with `TRUSTED_PROXIES` IP extraction and configurable `RATE_LIMIT_FAIL_OPEN` degradation.
- **HTTP Security Headers**: `X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`, `Permissions-Policy`, and `Strict-Transport-Security` (production).
- **Documentation**: See [DISTRIBUTED_ARCHITECTURE.md](docs/DISTRIBUTED_ARCHITECTURE.md), [REDIS_IMPLEMENTATION_REPORT.md](docs/REDIS_IMPLEMENTATION_REPORT.md), [RESILIENCE_TEST_REPORT.md](docs/RESILIENCE_TEST_REPORT.md), and [SCALABILITY_READINESS_REPORT.md](docs/SCALABILITY_READINESS_REPORT.md).
