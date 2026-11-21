"""Configuration management: YAML + environment variable overrides."""

import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent

# Load config.yaml if present
_config_data: dict = {}
_config_path = PROJECT_ROOT / "config.yaml"
if _config_path.exists():
    try:
        import yaml
        with open(_config_path) as f:
            _config_data = yaml.safe_load(f) or {}
    except Exception:
        pass

def _get(key_path: str, default=None):
    """Get value from YAML config by dot path (e.g. 'llm.provider')."""
    parts = key_path.split(".")
    val = _config_data
    for p in parts:
        val = (val or {}).get(p)
        if val is None:
            break
    return val if val is not None else default

# Paths (env overrides)
_data_dir = _get("paths", {}) or {}
_data_dir = _data_dir.get("data_dir", "data") if isinstance(_data_dir, dict) else "data"
DATA_DIR = Path(os.getenv("DATA_DIR", str(PROJECT_ROOT / _data_dir)))
KNOWLEDGE_BASE_DIR = DATA_DIR / "knowledge_base"
_chroma = (_get("paths") or {}).get("chroma_persist_dir", "chroma_db") if isinstance(_get("paths"), dict) else "chroma_db"
CHROMA_PERSIST_DIR = Path(os.getenv("CHROMA_PERSIST_DIR", str(PROJECT_ROOT / _chroma)))

# LLM
_llm = _get("llm") or {}
_provider = _llm.get("provider", "OPENAI") if isinstance(_llm, dict) else "OPENAI"
LLM_PROVIDER = os.getenv("LLM_PROVIDER", _provider).upper()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")

# Market data
_market = _get("market_data") or {}
MARKET_DATA_CACHE_TTL = int(os.getenv("MARKET_DATA_CACHE_TTL", _market.get("cache_ttl_seconds", 300) if isinstance(_market, dict) else 300))

# RAG
_rag = _get("rag") or {}
RAG_TOP_K = int(os.getenv("RAG_TOP_K", _rag.get("top_k", 5) if isinstance(_rag, dict) else 5))
RAG_SIMILARITY_THRESHOLD = float(os.getenv("RAG_SIMILARITY_THRESHOLD", _rag.get("similarity_threshold", 0.7) if isinstance(_rag, dict) else 0.7))

# Disclaimer (Regulatory Compliance)
FINANCIAL_DISCLAIMER = (
    "\n\n---\n"
    "*Disclaimer: This information is for educational purposes only and does not constitute "
    "financial, investment, tax, or legal advice. Always consult qualified professionals before "
    "making financial decisions. Past performance does not guarantee future results.*"
)
