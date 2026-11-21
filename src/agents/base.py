"""Base agent and shared utilities."""

from abc import ABC, abstractmethod
from typing import Any

from langchain_core.language_models import BaseChatModel
from langchain_core.messages import HumanMessage, SystemMessage

from src.core.config import FINANCIAL_DISCLAIMER


class BaseAgent(ABC):
    """Base class for all finance agents."""

    def __init__(self, llm: BaseChatModel, name: str):
        self.llm = llm
        self.name = name

    @abstractmethod
    def get_system_prompt(self) -> str:
        """Return agent-specific system prompt."""
        pass

    def _invoke(
        self,
        query: str,
        context: str = "",
        **kwargs: Any,
    ) -> str:
        """Invoke LLM with standard formatting."""
        system = self.get_system_prompt()
        user_content = query
        if context:
            user_content = f"Relevant context:\n{context}\n\nUser question: {query}"

        messages = [
            SystemMessage(content=system),
            HumanMessage(content=user_content),
        ]
        response = self.llm.invoke(messages, **kwargs)
        return response.content

    def respond(
        self,
        query: str,
        context: str = "",
        include_disclaimer: bool = True,
        **kwargs: Any,
    ) -> dict[str, Any]:
        """Generate response with metadata."""
        try:
            content = self._invoke(query, context=context, **kwargs)
            if include_disclaimer:
                content += FINANCIAL_DISCLAIMER
            return {
                "content": content,
                "agent_name": self.name,
                "sources": [],
                "citations": [],
                "success": True,
            }
        except Exception as e:
            return {
                "content": f"I encountered an error processing your request: {str(e)}. Please try rephrasing or ask something else.",
                "agent_name": self.name,
                "sources": [],
                "citations": [],
                "success": False,
            }
