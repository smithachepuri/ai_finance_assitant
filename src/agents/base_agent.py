from abc import ABC, abstractmethod
from typing import Optional

class BaseAgent(ABC):
    """
    Base class for all agents in the AI Finance Assistant.

    Each agent must implement:
    - can_handle(text)  — whether this agent should handle the text
    - handle(text, context) — actual logic to process the text

    Agents can optionally use context (conversation history, user state).
    """

    @abstractmethod
    def can_handle(self, text: str) -> bool:
        """
        Decide if the agent is responsible for answering the given text.
        Return True if this agent should handle the input.
        """
        pass

    @abstractmethod
    def handle(self, text: str, context: Optional[dict] = None) -> str:
        """
        Return the agent’s response to the user input.
        """
        pass

    def matches_keywords(self, text: str, keywords: list[str]) -> bool:
        """
        Optional helper: return True if any of the given keywords
        are present in the text.
        """
        text_lower = text.lower()
        return any(kw.lower() in text_lower for kw in keywords)
