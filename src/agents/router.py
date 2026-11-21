"""Query router for directing to appropriate agent."""

import json
from typing import Any

from langchain_core.language_models import BaseChatModel
from langchain_core.messages import HumanMessage, SystemMessage

AGENTS = [
    "finance_qa",
    "portfolio_analysis",
    "market_analysis",
    "goal_planning",
    "news_synthesizer",
    "tax_education",
]

ROUTER_PROMPT = """You are a query router for an AI Finance Assistant. Classify the user's query into ONE primary agent.

Available agents:
- finance_qa: General financial education, investing basics, concepts, terminology, how things work
- portfolio_analysis: Reviewing portfolios, analyzing holdings, allocation, diversification, rebalancing
- market_analysis: Current stock prices, market trends, indices, specific stock quotes, market performance
- goal_planning: Setting goals, retirement planning, saving strategies, emergency funds, debt payoff
- news_synthesizer: Financial news, earnings, market news, Fed policy, economic events
- tax_education: Taxes, IRAs, 401k, capital gains, tax-advantaged accounts, RMDs, tax strategy

Respond with valid JSON only: {"primary_agent": "<agent_name>", "confidence": 0.0-1.0}
Use the exact agent names above. Choose the single best match."""


def route_query(llm: BaseChatModel, query: str) -> dict[str, Any]:
    """Route user query to the appropriate agent."""
    try:
        messages = [
            SystemMessage(content=ROUTER_PROMPT),
            HumanMessage(content=query),
        ]
        response = llm.invoke(messages, temperature=0)
        text = response.content.strip()

        # Extract JSON (handle markdown code blocks)
        if "```" in text:
            text = text.split("```")[1].replace("json", "").strip()
        data = json.loads(text)

        primary = data.get("primary_agent", "finance_qa")
        if primary not in AGENTS:
            primary = "finance_qa"
        confidence = float(data.get("confidence", 0.8))

        return {
            "primary_agent": primary,
            "confidence": confidence,
        }
    except Exception:
        return {"primary_agent": "finance_qa", "confidence": 0.5}
