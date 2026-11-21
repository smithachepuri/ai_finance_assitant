"""Core configuration, models, and LLM factory."""

from .config import (
    PROJECT_ROOT,
    DATA_DIR,
    KNOWLEDGE_BASE_DIR,
    CHROMA_PERSIST_DIR,
    LLM_PROVIDER,
    OPENAI_API_KEY,
    GOOGLE_API_KEY,
    ANTHROPIC_API_KEY,
    MARKET_DATA_CACHE_TTL,
    RAG_TOP_K,
    RAG_SIMILARITY_THRESHOLD,
    FINANCIAL_DISCLAIMER,
)
from .models import (
    UserProfile,
    PortfolioHolding,
    Portfolio,
    AgentIntent,
    AgentResponse,
)
from .llm_factory import get_llm

__all__ = [
    "PROJECT_ROOT",
    "DATA_DIR",
    "KNOWLEDGE_BASE_DIR",
    "CHROMA_PERSIST_DIR",
    "LLM_PROVIDER",
    "OPENAI_API_KEY",
    "GOOGLE_API_KEY",
    "ANTHROPIC_API_KEY",
    "MARKET_DATA_CACHE_TTL",
    "RAG_TOP_K",
    "RAG_SIMILARITY_THRESHOLD",
    "FINANCIAL_DISCLAIMER",
    "UserProfile",
    "PortfolioHolding",
    "Portfolio",
    "AgentIntent",
    "AgentResponse",
    "get_llm",
]
