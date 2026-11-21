"""Custom exceptions for AI Finance Assistant."""


class FinanceAssistantError(Exception):
    """Base exception for finance assistant errors."""

    def __init__(self, message: str, details: str | None = None):
        self.message = message
        self.details = details
        super().__init__(self.message)


class ConfigurationError(FinanceAssistantError):
    """Raised when configuration is invalid or missing."""


class LLMError(FinanceAssistantError):
    """Raised when LLM invocation fails."""


class RAGError(FinanceAssistantError):
    """Raised when RAG/knowledge base operations fail."""


class MarketDataError(FinanceAssistantError):
    """Raised when market data fetch fails."""
