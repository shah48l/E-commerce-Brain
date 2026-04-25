# 🧠 E-commerce Operations Brain

> An AI-powered multi-agent system that operates like a smart operations 
> manager — investigating business issues, explaining root causes, 
> proposing corrective actions, and learning from the past.

---

## 📋 Table of Contents

- [Overview](#overview)
- [Demo](#demo)
- [Architecture](#architecture)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Getting Started](#getting-started)
- [API Reference](#api-reference)
- [Agent System](#agent-system)
- [Memory System](#memory-system)
- [Design Patterns](#design-patterns)
- [Testing](#testing)
- [Observability](#observability)
- [Future Roadmap](#future-roadmap)

---

## 🎯 Overview

The E-commerce Operations Brain answers business questions like:

> *"Why did sales drop on April 5th?"*

The system deploys 4 specialized AI agents that investigate in parallel,
synthesize a root cause, retrieve similar past incidents from memory,
propose corrective actions, and pause for **human approval** before
executing anything.

### Core Capabilities

| Capability | Description |
|-----------|-------------|
| 🔍 **Multi-Agent Investigation** | 4 specialized agents investigate sales, inventory, marketing, and support simultaneously |
| 🧠 **Root Cause Synthesis** | LLM synthesizes all findings into a clear explanation |
| 💾 **Semantic Memory** | ChromaDB retrieves similar past incidents using vector similarity |
| 🛠️ **Action Proposal** | System proposes corrective actions with impact assessment |
| 👤 **Human-in-the-Loop** | All actions require human approval before execution |
| 📊 **Full Observability** | Every agent decision traced in LangSmith |

---

## 🏗️ Architecture

### High-Level System Flow

```
┌─────────────────────────────────────────────────────────────┐
│                        USER INTERFACE                        │
│                    Streamlit (Port 8501)                     │
└─────────────────────────┬───────────────────────────────────┘
                          │ HTTP Request
                          ▼
┌─────────────────────────────────────────────────────────────┐
│                      API LAYER                               │
│              FastAPI + Uvicorn (Port 8000)                   │
│         Rate Limiting │ CORS │ Request Tracking              │
└─────────────────────────┬───────────────────────────────────┘
                          │ Invokes
                          ▼
┌─────────────────────────────────────────────────────────────┐
│                 LANGGRAPH ORCHESTRATOR                        │
│                                                              │
│  ┌──────────┐  ┌───────────┐  ┌───────────┐  ┌──────────┐  │
│  │  Sales   │  │ Inventory │  │ Marketing │  │ Support  │  │
│  │  Agent   │  │   Agent   │  │   Agent   │  │  Agent   │  │
│  └────┬─────┘  └─────┬─────┘  └─────┬─────┘  └────┬─────┘  │
│       └──────────────┴───────────────┴─────────────┘        │
│                              │                               │
│                    ┌─────────▼──────────┐                    │
│                    │  Synthesis Agent   │                    │
│                    │  (LLM Root Cause)  │                    │
│                    └─────────┬──────────┘                    │
│                              │                               │
│                    ┌─────────▼──────────┐                    │
│                    │  Memory Retrieval  │                    │
│                    │  (ChromaDB Search) │                    │
│                    └─────────┬──────────┘                    │
│                              │                               │
│                    ┌─────────▼──────────┐                    │
│                    │  Action Proposal   │                    │
│                    └─────────┬──────────┘                    │
│                              │                               │
│                    ┌─────────▼──────────┐                    │
│                    │  HITL Checkpoint   │◄── Human Approval  │
│                    └─────────┬──────────┘                    │
│                              │                               │
│                    ┌─────────▼──────────┐                    │
│                    │ Response Formatter │                    │
│                    └────────────────────┘                    │
└─────────────────────────────────────────────────────────────┘
                          │
          ┌───────────────┼───────────────┐
          ▼               ▼               ▼
┌──────────────┐  ┌──────────────┐  ┌──────────────┐
│  PostgreSQL  │  │    Redis     │  │   ChromaDB   │
│  (6 months  │  │ (Short-term  │  │ (Long-term   │
│   of data)  │  │   memory)    │  │   memory)    │
└──────────────┘  └──────────────┘  └──────────────┘
```

### LangGraph Agent Flow

```
[START]
   │
   ▼
[sales_agent] ──► [inventory_agent] ──► [marketing_agent] ──► [support_agent]
                                                                      │
                                                                      ▼
                                                               [synthesis]
                                                                      │
                                                                      ▼
                                                           [memory_retrieval]
                                                                      │
                                                                      ▼
                                                           [action_proposal]
                                                                      │
                                                                      ▼
                                                          [response_formatter]
                                                                      │
                                                                      ▼
                                                                    [END]
```

---

## 🛠️ Tech Stack

| Layer | Technology | Justification |
|-------|-----------|---------------|
| **Frontend** | Streamlit | Rapid UI for internal ops tools |
| **Backend** | FastAPI + Uvicorn | Async-native, high performance |
| **Agent Orchestration** | LangGraph | Explicit state machine, HITL support |
| **LLM** | Claude (via EPAM DIAL) | Best-in-class tool use and reasoning |
| **Short-term Memory** | Redis | Sub-millisecond session management |
| **Long-term Memory** | ChromaDB | Vector similarity for semantic search |
| **Database** | PostgreSQL | ACID compliance, relational integrity |
| **ORM** | SQLAlchemy (async) | Async-native, connection pooling |
| **Logging** | Loguru | Structured, human-readable logs |
| **Observability** | LangSmith | Full agent trace visibility |
| **Package Manager** | uv | Fast, deterministic dependency resolution |
| **Containers** | Docker + Compose | Reproducible environments |

---

## 📁 Project Structure

```
ecommerce_brain/
│
├── app/
│   ├── api/
│   │   ├── __init__.py
│   │   └── routes/
│   │       ├── __init__.py
│   │       └── investigate.py      # API endpoints
│   │
│   ├── agents/
│   │   ├── __init__.py
│   │   ├── orchestrator.py         # LangGraph graph definition
│   │   ├── nodes.py                # Agent node implementations
│   │   └── state.py                # Shared state TypedDict
│   │
│   ├── tools/
│   │   ├── __init__.py
│   │   ├── sales_tools.py          # Sales data queries
│   │   ├── inventory_tools.py      # Inventory queries
│   │   ├── marketing_tools.py      # Campaign queries
│   │   └── support_tools.py        # Support ticket queries
│   │
│   ├── memory/
│   │   ├── __init__.py
│   │   ├── short_term.py           # Redis session management
│   │   └── long_term.py            # ChromaDB vector store
│   │
│   ├── db/
│   │   ├── __init__.py
│   │   ├── models.py               # SQLAlchemy ORM models
│   │   ├── session.py              # Async engine + session factory
│   │   └── seed.py                 # 6 months of realistic data
│   │
│   ├── core/
│   │   ├── __init__.py
│   │   ├── config.py               # Pydantic settings management
│   │   ├── logging.py              # Loguru configuration
│   │   ├── middleware.py           # Request ID + error handling
│   │   └── rate_limit.py           # SlowAPI rate limiting
│   │
│   ├── utils/
│   │   └── export.py               # CSV export utilities
│   │
│   ├── audio/
│   │   └── whisper_input.py        # Voice input (Whisper)
│   │
│   └── main.py                     # FastAPI app + lifespan
│
├── tests/
│   ├── unit/
│   │   ├── test_tools.py           # Sales tools tests
│   │   ├── test_inventory_tools.py # Inventory tools tests
│   │   ├── test_support_tools.py   # Support tools tests
│   │   └── test_memory.py          # Memory layer tests
│   │
│   └── integration/
│       └── test_api.py             # API endpoint tests
│
├── logs/                           # Loguru output (gitignored)
├── chroma_db/                      # ChromaDB persistence (gitignored)
├── docker-compose.yml              # Infrastructure definition
├── Dockerfile                      # App container
├── pyproject.toml                  # Dependencies (uv)
├── .env.example                    # Environment template
└── README.md
```

---

## 🗄️ Database Schema

```
┌─────────────────┐       ┌──────────────────┐
│    products     │       │   daily_sales    │
├─────────────────┤       ├──────────────────┤
│ id (PK)         │◄──────│ product_id (FK)  │
│ name            │       │ sale_date        │
│ category        │       │ region           │
│ sku (UNIQUE)    │       │ orders           │
│ price           │       │ revenue          │
│ stock_level     │       │ units_sold       │
│ reorder_point   │       │ avg_order_value  │
│ reorder_qty     │       │ returns          │
└─────────────────┘       └──────────────────┘
         │
         │                ┌──────────────────┐
         └───────────────►│ support_tickets  │
                          ├──────────────────┤
                          │ ticket_date      │
                          │ issue_type       │
                          │ sentiment        │
                          │ product_id (FK)  │
                          │ region           │
                          │ is_resolved      │
                          └──────────────────┘

┌─────────────────┐       ┌──────────────────┐
│   campaigns     │       │    incidents     │
├─────────────────┤       ├──────────────────┤
│ name            │       │ title            │
│ channel         │       │ description      │
│ status          │       │ root_cause       │
│ budget          │       │ affected_areas   │
│ spend           │       │ actions_taken    │
│ impressions     │       │ outcome          │
│ conversions     │       │ revenue_impact   │
│ start_date      │       │ embedding_id     │
│ end_date        │       └──────────────────┘
└─────────────────┘
```

---

## 🚀 Getting Started

### Prerequisites

```
- Python 3.11+
- Docker Desktop
- uv package manager
- EPAM DIAL API key
- LangSmith API key
```

### Installation

**1. Clone the repository**
```bash
git clone <repo-url>
cd ecommerce_brain
```

**2. Install uv**
```bash
# Windows
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"

# Mac/Linux
curl -LsSf https://astral.sh/uv/install.sh | sh
```

**3. Install dependencies**
```bash
uv sync
```

**4. Configure environment**
```bash
cp .env.example .env
# Edit .env with your API keys
```

**5. Start infrastructure**
```bash
docker compose up postgres redis -d
```

**6. Seed the database**
```bash
uv run python -m app.db.seed
```

**7. Start the API**
```bash
uv run uvicorn app.main:app --reload
```

**8. Start the UI**
```bash
uv run streamlit run app/streamlit_app.py
```

**9. Open in browser**
```
UI  → http://localhost:8501
API → http://localhost:8000/docs
```

---

## 📡 API Reference

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/v1/investigate` | Start multi-agent investigation |
| `POST` | `/api/v1/actions/approve` | Approve or reject proposed actions |
| `GET` | `/api/v1/session/{id}` | Get investigation session state |
| `GET` | `/api/v1/incidents` | List all past incidents |
| `GET` | `/health` | System health check |

### Example Request

```bash
curl -X POST http://localhost:8000/api/v1/investigate \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Why did sales drop on April 5th?",
    "target_date": "2025-04-05"
  }'
```

### Example Response

```json
{
  "session_id": "uuid-v4",
  "status": "completed",
  "root_cause": "Revenue dropped 11% due to critical stockouts...",
  "proposed_actions": [
    {
      "action_id": "restock_ELEC-001",
      "type": "restock",
      "description": "Restock Wireless Headphones Pro",
      "impact": "high",
      "requires_approval": true
    }
  ],
  "similar_incidents": [...],
  "requires_approval": true
}
```

---

## 🤖 Agent System

### Shared State

Every node reads from and writes to a shared `AgentState` TypedDict:

```python
class AgentState(TypedDict):
    session_id: str
    user_query: str
    target_date: str
    sales_findings: Optional[dict]
    inventory_findings: Optional[dict]
    marketing_findings: Optional[dict]
    support_findings: Optional[dict]
    root_cause: Optional[str]
    similar_incidents: Optional[list]
    proposed_actions: Optional[list]
    requires_approval: bool
    investigation_complete: bool
    final_response: Optional[str]
```

### Agent Responsibilities

| Agent | Responsibility | Tools Used |
|-------|---------------|------------|
| **Sales Agent** | Revenue analysis, drop detection | `get_daily_revenue`, `compare_revenue`, `get_revenue_by_product` |
| **Inventory Agent** | Stock level monitoring, stockout impact | `get_low_stock_products`, `get_stockout_impact` |
| **Marketing Agent** | Campaign performance, paused campaigns | `get_paused_campaigns`, `get_campaign_performance_summary` |
| **Support Agent** | Ticket volume, sentiment analysis | `get_ticket_volume`, `get_issue_breakdown`, `get_sentiment_summary` |
| **Synthesis Agent** | LLM root cause generation | Claude API |
| **Memory Agent** | Similar incident retrieval | ChromaDB semantic search |
| **Action Proposal** | Corrective action generation | Business rules engine |

---

## 💾 Memory System

### Short-term Memory (Redis)

```
Session data → TTL: 1 hour
Agent findings → shared across nodes
Key pattern: session:{id}, findings:{id}:{agent}
```

### Long-term Memory (ChromaDB)

```
Past incidents → embedded as vectors
Query: "sales drop due to stockout"
Returns: semantically similar past incidents
Model: all-MiniLM-L6-v2 (384 dimensions)
Similarity: Cosine distance
```

---

## 🏛️ Design Patterns

| Pattern | Where Used | Why |
|---------|-----------|-----|
| **Repository Pattern** | `app/tools/` | Decouples agents from SQL |
| **Orchestrator Pattern** | `app/agents/orchestrator.py` | Controls agent flow |
| **Singleton Pattern** | `get_settings()` with `@lru_cache` | One settings instance |
| **State Machine** | LangGraph graph | Explicit, debuggable flow |
| **Dependency Injection** | FastAPI `Depends()` | Testable, modular |
| **Factory Pattern** | `AsyncSessionLocal` | Consistent session creation |

### SOLID Principles Applied

```
S → Single Responsibility
    Each tool file owns one domain
    Each agent has one investigation area

O → Open/Closed
    Add new agents without modifying existing ones
    New tools without changing agent logic

L → Liskov Substitution
    Any LLM client can replace DIAL client
    Any vector DB can replace ChromaDB

I → Interface Segregation
    Sales tools don't expose inventory methods
    Memory layer separated into short/long term

D → Dependency Inversion
    Agents depend on tool abstractions
    Not on direct database connections
```

---

## 🧪 Testing

```bash
# Run all tests
uv run pytest tests/ -v

# Run unit tests only
uv run pytest tests/unit/ -v

# Run integration tests only
uv run pytest tests/integration/ -v

# Run with coverage
uv run pytest tests/ --cov=app --cov-report=term-missing
```

### Test Coverage

| Module | Test Type | Tests |
|--------|-----------|-------|
| `sales_tools.py` | Unit | Drop detection, normal day |
| `inventory_tools.py` | Unit | Low stock, empty results |
| `support_tools.py` | Unit | Spike detection, normal day |
| `short_term.py` | Unit | Save/retrieve, missing session |
| `API endpoints` | Integration | Health, incidents, validation |

---

## 📈 Observability

### Loguru Structured Logging

```
🕐 13:10:02 [INFO]
  📍 agents.nodes:sales_node:39
  💬 📉 Sales Agent waking up — investigating 2025-04-05

🕐 13:10:04 [SUCCESS]
  📍 agents.nodes:synthesis_node:159
  💬 🧠 Root cause identified — synthesis complete
```

### LangSmith Traces

Every investigation produces a full trace:

```
LangGraph Run
├── sales_agent      → 0.03s
├── inventory_agent  → 0.02s
├── marketing_agent  → 0.02s
├── support_agent    → 0.03s
├── synthesis        → 2.51s  ← LLM call
├── memory_retrieval → 0.82s  ← ChromaDB
├── action_proposal  → 0.00s
└── response_formatter → 0.00s
Total: ~3.5s
```

---

## 🔮 Future Roadmap

### Short Term
- [ ] **Parallel Agent Execution** — LangGraph Send API (4x faster)
- [ ] **WebSocket Streaming** — Real-time agent updates to UI
- [ ] **JWT Authentication** — Role-based access control
- [ ] **Real Action Execution** — Warehouse and campaign API integrations

### Medium Term
- [ ] **Celery Task Queue** — Handle 1000+ concurrent investigations
- [ ] **Scheduled Investigations** — Daily automated health checks
- [ ] **Anomaly Detection** — Proactive alerts before users ask
- [ ] **CI/CD Pipeline** — GitHub Actions auto-deploy

### Long Term
- [ ] **Fine-tuned LLM** — Trained on historical incident data
- [ ] **Distributed Agents** — Each agent as independent microservice
- [ ] **Real-time Data Pipeline** — Kafka for live sales events
- [ ] **Multi-tenant Support** — Isolated data per business unit

---

## 🌍 Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `DATABASE_URL` | PostgreSQL connection string | ✅ |
| `REDIS_URL` | Redis connection string | ✅ |
| `DIAL_API_KEY` | EPAM DIAL API key | ✅ |
| `DIAL_BASE_URL` | DIAL endpoint URL | ✅ |
| `DIAL_MODEL` | Model deployment name | ✅ |
| `LANGCHAIN_API_KEY` | LangSmith API key | ⚡ Optional |
| `LANGCHAIN_TRACING_V2` | Enable LangSmith tracing | ⚡ Optional |
| `APP_ENV` | development / production | ✅ |
| `DEBUG` | Enable SQL logging | ✅ |

---

## 📄 License

Internal project — EPAM Systems Training Batch #9 FY25

---

*Built with ❤️ as part of Agentic AI Final Project*