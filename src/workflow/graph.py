"""LangGraph workflow orchestration for AI Finance Assistant."""

import re
from typing import Any

from langgraph.graph import StateGraph, END

from src.agents import (
    route_query,
    FinanceQAAgent,
    PortfolioAnalysisAgent,
    MarketAnalysisAgent,
    GoalPlanningAgent,
    NewsSynthesizerAgent,
    TaxEducationAgent,
)
from src.core.llm_factory import get_llm
from src.core.config import RAG_TOP_K, OPENAI_API_KEY
from src.rag import KnowledgeBaseService
from src.data import MarketDataService

# Use lightweight embeddings for graph - OpenAI has good compatibility
try:
    from langchain_openai import OpenAIEmbeddings
    from langchain_community.embeddings import HuggingFaceEmbeddings
    DEFAULT_EMBEDDINGS = (
        OpenAIEmbeddings(model="text-embedding-3-small")
        if OPENAI_API_KEY
        else HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
    )
except Exception:
    from langchain_community.embeddings import HuggingFaceEmbeddings
    DEFAULT_EMBEDDINGS = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")


class FinanceAssistantGraph:
    """Multi-agent finance assistant using LangGraph."""

    def __init__(
        self,
        llm=None,
        embeddings=None,
        knowledge_base: KnowledgeBaseService | None = None,
        market_data: MarketDataService | None = None,
    ):
        self.llm = llm or get_llm()
        self.embeddings = embeddings or DEFAULT_EMBEDDINGS
        self.kb = knowledge_base or KnowledgeBaseService(embeddings=self.embeddings)
        self.market_data = market_data or MarketDataService()

        # Initialize agents
        self.agents = {
            "finance_qa": FinanceQAAgent(self.llm, "Finance Q&A"),
            "portfolio_analysis": PortfolioAnalysisAgent(self.llm, "Portfolio Analysis"),
            "market_analysis": MarketAnalysisAgent(self.llm, "Market Analysis"),
            "goal_planning": GoalPlanningAgent(self.llm, "Goal Planning"),
            "news_synthesizer": NewsSynthesizerAgent(self.llm, "News Synthesizer"),
            "tax_education": TaxEducationAgent(self.llm, "Tax Education"),
        }

        self.graph = self._build_graph()

    def _extract_symbols(self, text: str) -> list[str]:
        """Extract potential stock symbols from query (e.g., $AAPL, AAPL)."""
        symbols = list(re.findall(r'\$([A-Z]{2,5})\b', text, re.IGNORECASE))
        text_lower = text.lower()
        if any(kw in text_lower for kw in ["stock", "quote", "price", "trading", "symbol", "shares"]):
            symbols.extend(re.findall(r'\b([A-Z]{2,5})\b', text))
        skip = {"THE", "AND", "FOR", "ARE", "BUT", "NOT", "YOU", "ALL", "CAN", "HAD", "HER", "WAS", "ONE", "OUR", "OUT", "HAS", "HOW", "ITS", "MAY", "NOW", "OLD", "SEE", "WAY", "WHO", "DID", "GET", "LET", "PUT", "SAY", "TOO", "USE", "ETF", "IRA", "HSA", "RMD"}
        return list(dict.fromkeys([s.upper() for s in symbols if s.upper() not in skip]))[:5]

    def _get_market_context(self, query: str) -> str:
        """Fetch relevant market data for the query."""
        symbols = self._extract_symbols(query)
        if not symbols:
            overview = self.market_data.get_market_overview()
        else:
            overview = self.market_data.get_multiple_quotes(symbols)

        parts = []
        for sym, data in overview.items():
            if "error" in data and not data.get("price"):
                continue
            price = data.get("price", "N/A")
            change = data.get("change_percent")
            if change is not None:
                parts.append(f"{sym}: ${price} ({change:+.2f}%)")
            else:
                parts.append(f"{sym}: ${price}")
        return "\n".join(parts) if parts else ""

    def _route_node(self, state: dict) -> dict:
        """Route query to appropriate agent."""
        query = state["query"]
        routing = route_query(self.llm, query)
        state["routing"] = routing
        state["primary_agent"] = routing["primary_agent"]
        return state

    def _rag_node(self, state: dict) -> dict:
        """Retrieve relevant context from knowledge base."""
        query = state["query"]
        try:
            context = self.kb.get_context_for_rag(query, k=RAG_TOP_K)
            sources = self.kb.get_sources_for_citation(query, k=RAG_TOP_K)
        except Exception:
            context = "No relevant articles found in the knowledge base."
            sources = []
        state["rag_context"] = context
        state["sources"] = sources
        return state

    def _market_node(self, state: dict) -> dict:
        """Fetch market data if relevant."""
        agent = state.get("primary_agent", "")
        if agent == "market_analysis" or "stock" in state["query"].lower() or "price" in state["query"].lower():
            state["market_context"] = self._get_market_context(state["query"])
        else:
            state["market_context"] = ""
        return state

    def _agent_node(self, state: dict) -> dict:
        """Invoke the appropriate agent."""
        agent_name = state["primary_agent"]
        agent = self.agents[agent_name]

        context_parts = [state.get("rag_context", "")]
        if state.get("market_context"):
            context_parts.append(f"Current market data:\n{state['market_context']}")
        context = "\n\n".join(p for p in context_parts if p)

        response = agent.respond(
            query=state["query"],
            context=context,
            include_disclaimer=True,
        )
        response["sources"] = state.get("sources", [])
        state["response"] = response
        return state

    def _build_graph(self) -> StateGraph:
        """Build the LangGraph workflow."""

        def route_node(state):
            return self._route_node(state)

        def rag_node(state):
            return self._rag_node(state)

        def market_node(state):
            return self._market_node(state)

        def agent_node(state):
            return self._agent_node(state)

        workflow = StateGraph(dict)

        workflow.add_node("route", route_node)
        workflow.add_node("rag", rag_node)
        workflow.add_node("market", market_node)
        workflow.add_node("agent", agent_node)

        workflow.set_entry_point("route")
        workflow.add_edge("route", "rag")
        workflow.add_edge("rag", "market")
        workflow.add_edge("market", "agent")
        workflow.add_edge("agent", END)

        return workflow.compile()

    def invoke(self, query: str, **kwargs) -> dict[str, Any]:
        """Process a user query through the workflow."""
        initial_state = {
            "query": query,
            "rag_context": "",
            "market_context": "",
            "sources": [],
            "routing": {},
            "primary_agent": "finance_qa",
            "response": {},
        }
        result = self.graph.invoke(initial_state, **kwargs)
        return result.get("response", {})


def create_assistant(**kwargs) -> FinanceAssistantGraph:
    """Factory to create the finance assistant graph."""
    return FinanceAssistantGraph(**kwargs)
