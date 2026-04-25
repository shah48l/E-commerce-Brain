from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
import os
from app.core.config import get_settings

settings = get_settings()

# Set LangSmith env vars BEFORE any langgraph/langchain imports
os.environ["LANGCHAIN_API_KEY"] = settings.LANGCHAIN_API_KEY
os.environ["LANGCHAIN_TRACING_V2"] = settings.LANGCHAIN_TRACING_V2
os.environ["LANGCHAIN_PROJECT"] = settings.LANGCHAIN_PROJECT

from app.db.session import create_tables, AsyncSessionLocal
from app.core.logging import setup_logging
from app.core.middleware import RequestIDMiddleware, GlobalErrorHandler
from app.core.rate_limiting import limiter, rate_limit_exceeded_handler
from app.memory.long_term import long_term_memory
from app.api.routes.investigate import router

# Setup logging
os.makedirs("logs", exist_ok=True)
logger = setup_logging(debug=settings.DEBUG)

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("🚀 Starting E-commerce Operations Brain...")
    await create_tables()
    logger.info("✅ Database tables ready")
    async with AsyncSessionLocal() as session:
        await long_term_memory.load_incidents_from_db(session)
    logger.info("✅ Long-term memory ready")
    logger.info("✅ System ready to accept requests")
    yield
    logger.info("👋 Shutting down...")


app = FastAPI(
    title="Ecommerce Brain",
    description="AI-powered e-commerce operations brain",
    version="1.0.0",
    lifespan=lifespan
)

# ── Middleware ─────────────────────────
app.add_middleware(GlobalErrorHandler)
app.add_middleware(RequestIDMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8501"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

# ── Rate Limiting ──────────────────────────────────────
app.state.limiter = limiter
app.add_exception_handler(
    RateLimitExceeded,
    rate_limit_exceeded_handler
)

# ── Routes ─────────────────────────────────────────────
app.include_router(router)


@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "env": settings.APP_ENV,
        "version": "1.0.0"
    }