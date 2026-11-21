"""LLM factory for multi-provider support."""

from langchain_core.language_models import BaseChatModel
from langchain_openai import ChatOpenAI
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_anthropic import ChatAnthropic

from .config import (
    PROJECT_ROOT,
    LLM_PROVIDER,
    OPENAI_API_KEY,
    GOOGLE_API_KEY,
    ANTHROPIC_API_KEY,
)

# Default models from config.yaml if available
def _llm_default(key: str, fallback: str) -> str:
    try:
        import yaml
        p = PROJECT_ROOT / "config.yaml"
        if p.exists():
            with open(p) as f:
                data = yaml.safe_load(f) or {}
            llm = (data.get("llm") or {})
            return llm.get(key, fallback) if isinstance(llm, dict) else fallback
    except Exception:
        pass
    return fallback

def get_llm(
    model: str | None = None,
    temperature: float = 0.3,
    provider: str | None = None,
) -> BaseChatModel:
    """
    Get LLM instance based on configured provider.
    Supports OpenAI GPT, Google Gemini, and Anthropic Claude.
    """
    provider = provider or LLM_PROVIDER

    if provider == "OPENAI":
        if not OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY not set. Add to .env file.")
        return ChatOpenAI(
            model=model or _llm_default("openai_model", "gpt-4o-mini"),
            temperature=temperature,
            api_key=OPENAI_API_KEY,
        )
    elif provider == "GOOGLE":
        if not GOOGLE_API_KEY:
            raise ValueError("GOOGLE_API_KEY not set. Add to .env file.")
        return ChatGoogleGenerativeAI(
            model=model or _llm_default("google_model", "gemini-1.5-flash"),
            temperature=temperature,
            google_api_key=GOOGLE_API_KEY,
        )
    elif provider == "ANTHROPIC":
        if not ANTHROPIC_API_KEY:
            raise ValueError("ANTHROPIC_API_KEY not set. Add to .env file.")
        return ChatAnthropic(
            model=model or _llm_default("anthropic_model", "claude-sonnet-4-20250514"),
            temperature=temperature,
            api_key=ANTHROPIC_API_KEY,
        )
    else:
        raise ValueError(
            f"Unknown LLM provider: {provider}. "
            "Use OPENAI, GOOGLE, or ANTHROPIC."
        )
