"""Tests for LLM factory."""

import pytest
from unittest.mock import patch

from src.core.llm_factory import get_llm


def test_get_llm_openai_returns_chat_openai():
    """get_llm with OPENAI provider returns ChatOpenAI when key is set."""
    with patch("src.core.llm_factory.LLM_PROVIDER", "OPENAI"), \
         patch("src.core.llm_factory.OPENAI_API_KEY", "sk-test-key"):
        llm = get_llm()
    from langchain_openai import ChatOpenAI
    assert isinstance(llm, ChatOpenAI)
    # LangChain may store api_key in model_kwargs or as private attr
    assert llm.model_name == "gpt-4o-mini" or "gpt-4o-mini" in str(llm.model_name)


def test_get_llm_openai_raises_when_key_missing():
    """get_llm raises ValueError when OPENAI selected but key missing."""
    with patch("src.core.llm_factory.LLM_PROVIDER", "OPENAI"), \
         patch("src.core.llm_factory.OPENAI_API_KEY", ""):
        with pytest.raises(ValueError, match="OPENAI_API_KEY not set"):
            get_llm()


def test_get_llm_google_raises_when_key_missing():
    """get_llm raises when GOOGLE selected but key missing."""
    with patch("src.core.llm_factory.LLM_PROVIDER", "GOOGLE"), \
         patch("src.core.llm_factory.GOOGLE_API_KEY", ""):
        with pytest.raises(ValueError, match="GOOGLE_API_KEY not set"):
            get_llm()


def test_get_llm_anthropic_raises_when_key_missing():
    """get_llm raises when ANTHROPIC selected but key missing."""
    with patch("src.core.llm_factory.LLM_PROVIDER", "ANTHROPIC"), \
         patch("src.core.llm_factory.ANTHROPIC_API_KEY", ""):
        with pytest.raises(ValueError, match="ANTHROPIC_API_KEY not set"):
            get_llm()


def test_get_llm_unknown_provider_raises():
    """get_llm raises for unknown provider."""
    with patch("src.core.llm_factory.LLM_PROVIDER", "UNKNOWN"):
        with pytest.raises(ValueError, match="Unknown LLM provider"):
            get_llm()


def test_get_llm_respects_provider_param():
    """get_llm(provider=...) overrides config."""
    with patch("src.core.llm_factory.LLM_PROVIDER", "ANTHROPIC"), \
         patch("src.core.llm_factory.OPENAI_API_KEY", "sk-test"):
        llm = get_llm(provider="OPENAI")
    from langchain_openai import ChatOpenAI
    assert isinstance(llm, ChatOpenAI)


def test_get_llm_respects_model_param():
    """get_llm(model=...) passes model to ChatOpenAI."""
    with patch("src.core.llm_factory.LLM_PROVIDER", "OPENAI"), \
         patch("src.core.llm_factory.OPENAI_API_KEY", "sk-test"):
        llm = get_llm(model="gpt-4o")
    assert llm.model_name == "gpt-4o"
