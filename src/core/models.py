"""Data models for AI Finance Assistant."""

from typing import Optional
from pydantic import BaseModel, Field


class UserProfile(BaseModel):
    """User profile for personalization."""
    knowledge_level: str = "beginner"  # beginner, intermediate, advanced
    risk_tolerance: str = "moderate"  # conservative, moderate, aggressive
    investment_goals: list[str] = Field(default_factory=list)
    interests: list[str] = Field(default_factory=list)


class PortfolioHolding(BaseModel):
    """Single portfolio holding."""
    symbol: str
    shares: float
    average_cost: Optional[float] = None
    current_price: Optional[float] = None
    value: Optional[float] = None


class Portfolio(BaseModel):
    """User portfolio for analysis."""
    holdings: list[PortfolioHolding] = Field(default_factory=list)
    total_value: Optional[float] = None
    cash_balance: float = 0.0


class AgentIntent(BaseModel):
    """Routing intent for query classification."""
    primary_agent: str
    confidence: float
    secondary_agents: list[str] = Field(default_factory=list)


class AgentResponse(BaseModel):
    """Standardized agent response."""
    content: str
    agent_name: str
    sources: list[str] = Field(default_factory=list)
    citations: list[str] = Field(default_factory=list)
    disclaimer: bool = True
