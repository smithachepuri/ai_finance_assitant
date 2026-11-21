#!/usr/bin/env python3
"""AI Finance Assistant - Streamlit Application."""

import streamlit as st
import plotly.express as px
import pandas as pd

from src.workflow import create_assistant
from src.data import MarketDataService
from src.core.config import FINANCIAL_DISCLAIMER

# Page config
st.set_page_config(
    page_title="AI Finance Assistant",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS for polished UI
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&display=swap');
    
    .stApp {
        font-family: 'DM Sans', sans-serif;
    }
    
    .main-header {
        background: linear-gradient(135deg, #0f766e 0%, #134e4a 100%);
        padding: 1.5rem;
        border-radius: 12px;
        color: white;
        margin-bottom: 2rem;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    
    .main-header h1 {
        margin: 0;
        font-weight: 700;
    }
    
    .agent-badge {
        display: inline-block;
        padding: 0.25rem 0.75rem;
        border-radius: 20px;
        font-size: 0.8rem;
        background: #0d9488;
        color: white;
        margin-top: 0.5rem;
    }
    
    .chat-message {
        padding: 1rem;
        border-radius: 12px;
        margin-bottom: 1rem;
    }
    
    .user-message {
        background: #ccfbf1;
        border-left: 4px solid #0d9488;
    }
    
    .assistant-message {
        background: #f0fdfa;
        border-left: 4px solid #14b8a6;
    }
    
    .metric-card {
        background: white;
        padding: 1.25rem;
        border-radius: 12px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.06);
        border: 1px solid #e5e7eb;
        margin-bottom: 1rem;
    }
    
    .metric-value {
        font-size: 1.5rem;
        font-weight: 700;
        color: #0f766e;
    }
    
    .positive { color: #059669; }
    .negative { color: #dc2626; }
</style>
""", unsafe_allow_html=True)


@st.cache_resource
def get_assistant():
    """Load the finance assistant (cached)."""
    try:
        return create_assistant()
    except Exception as e:
        st.error(f"Could not initialize assistant: {e}")
        return None


@st.cache_resource
def get_market_service():
    """Load market data service (cached)."""
    return MarketDataService()


def render_chat():
    """Conversational interface."""
    st.markdown('<div class="main-header"><h1>💬 Finance Chat</h1><p>Ask anything about investing, taxes, goals, or markets. I\'ll explain in plain English.</p></div>', unsafe_allow_html=True)

    if "messages" not in st.session_state:
        st.session_state.messages = []

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            if msg.get("agent"):
                st.caption(f"Answered by: {msg['agent']}")

    if prompt := st.chat_input("Ask a finance question..."):
        st.session_state.messages.append({"role": "user", "content": prompt})

        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            assistant = get_assistant()
            if assistant:
                with st.spinner("Thinking..."):
                    try:
                        response = assistant.invoke(prompt)
                        content = response.get("content", "I couldn't process that. Please try again.")
                        agent = response.get("agent_name", "")
                        st.markdown(content)
                        if agent:
                            st.caption(f"Answered by: {agent}")
                        st.session_state.messages.append({
                            "role": "assistant",
                            "content": content,
                            "agent": agent,
                        })
                    except Exception as e:
                        err_msg = f"An error occurred: {str(e)}. Please try again."
                        st.error(err_msg)
                        st.session_state.messages.append({
                            "role": "assistant",
                            "content": err_msg,
                            "agent": "",
                        })
            else:
                st.error("Assistant not available. Check your API keys in .env")
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": "Assistant unavailable.",
                    "agent": "",
                })


def render_market_overview():
    """Market overview with real-time data."""
    st.markdown('<div class="main-header"><h1>📈 Market Overview</h1><p>Real-time data for major indices</p></div>', unsafe_allow_html=True)

    market_service = get_market_service()

    with st.spinner("Fetching market data..."):
        overview = market_service.get_market_overview()

    if not overview:
        st.warning("Could not fetch market data. Check your connection.")
        return

    indices = {"^GSPC": "S&P 500", "^DJI": "Dow Jones", "^IXIC": "Nasdaq", "^RUT": "Russell 2000", "SPY": "S&P 500 ETF", "QQQ": "Nasdaq ETF"}
    cols = st.columns(3)
    for i, (symbol, name) in enumerate(indices.items()):
        if symbol in overview:
            data = overview[symbol]
            with cols[i % 3]:
                price = data.get("price")
                change_pct = data.get("change_percent")
                if price is not None:
                    change_str = f"{change_pct:+.2f}%" if change_pct is not None else "N/A"
                    st.metric(name, f"${price:,.2f}", change_str)
                else:
                    st.metric(name, "N/A", "—")

    st.divider()
    st.subheader("Get a Quote")
    symbol_input = st.text_input("Enter symbol (e.g., AAPL, MSFT)", key="quote_symbol").strip().upper()
    if symbol_input:
        quote = market_service.get_quote(symbol_input)
        if quote.get("price"):
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Price", f"${quote['price']:,.2f}", f"{quote.get('change_percent', 0):+.2f}%" if quote.get("change_percent") is not None else "—")
            with col2:
                st.metric("Change", f"${quote.get('change', 0):,.2f}" if quote.get("change") is not None else "—", "")
            with col3:
                st.metric("Volume", f"{quote.get('volume', 0):,}" if quote.get("volume") else "—", "")
        else:
            st.error(quote.get("error", "Symbol not found"))


def render_portfolio_dashboard():
    """Portfolio analysis dashboard with sample/input holdings."""
    st.markdown('<div class="main-header"><h1>📊 Portfolio Dashboard</h1><p>Analyze your portfolio allocation and get insights</p></div>', unsafe_allow_html=True)

    if "portfolio_holdings" not in st.session_state:
        st.session_state.portfolio_holdings = [
            {"symbol": "AAPL", "shares": 10, "cost": 150},
            {"symbol": "MSFT", "shares": 5, "cost": 300},
            {"symbol": "VTI", "shares": 20, "cost": 220},
            {"symbol": "BND", "shares": 15, "cost": 75},
        ]

    with st.expander("Edit Portfolio Holdings", expanded=False):
        num = st.number_input("Number of holdings", min_value=1, max_value=20, value=len(st.session_state.portfolio_holdings), key="num_holdings")
        new_holdings = []
        for i in range(int(num)):
            c1, c2, c3 = st.columns(3)
            with c1:
                sym = st.text_input(f"Symbol {i+1}", value=st.session_state.portfolio_holdings[i]["symbol"] if i < len(st.session_state.portfolio_holdings) else "", key=f"sym_{i}")
            with c2:
                sh = st.number_input(f"Shares {i+1}", min_value=0.0, value=float(st.session_state.portfolio_holdings[i]["shares"]) if i < len(st.session_state.portfolio_holdings) else 0.0, key=f"sh_{i}")
            with c3:
                cost = st.number_input(f"Cost Basis {i+1}", min_value=0.0, value=float(st.session_state.portfolio_holdings[i].get("cost", 0)), key=f"cost_{i}")
            if sym:
                new_holdings.append({"symbol": sym.upper(), "shares": sh, "cost": cost})
        if st.button("Update Portfolio"):
            st.session_state.portfolio_holdings = new_holdings
            st.rerun()

    market_service = get_market_service()
    holdings = st.session_state.portfolio_holdings
    rows = []
    total_value = 0
    for h in holdings:
        if not h.get("symbol"):
            continue
        quote = market_service.get_quote(h["symbol"])
        price = quote.get("price") or h.get("cost", 0)
        value = float(h.get("shares", 0)) * price
        total_value += value
        rows.append({
            "Symbol": h["symbol"],
            "Shares": h["shares"],
            "Price": price,
            "Value": round(value, 2),
            "Cost Basis": h.get("cost", 0) * h.get("shares", 0),
        })

    if not rows:
        st.info("Add holdings above to see your portfolio analysis.")
        return

    df = pd.DataFrame(rows)
    df["Allocation %"] = (df["Value"] / df["Value"].sum() * 100).round(1)

    st.subheader("Holdings")
    st.dataframe(df, use_container_width=True, hide_index=True)

    st.subheader("Allocation")
    fig = px.pie(df, values="Value", names="Symbol", title="Portfolio Allocation", color_discrete_sequence=px.colors.sequential.Teal_r)
    st.plotly_chart(fig, use_container_width=True)

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Value", f"${total_value:,.2f}", "")
    with col2:
        total_cost = df["Cost Basis"].sum()
        pnl = total_value - total_cost
        pnl_pct = (pnl / total_cost * 100) if total_cost else 0
        st.metric("Total Gain/Loss", f"${pnl:,.2f}", f"{pnl_pct:+.1f}%")
    with col3:
        st.metric("Holdings", len(rows), "")

    st.divider()
    st.subheader("Ask About This Portfolio")
    st.caption("Go to the Chat tab and ask: 'Analyze my portfolio' or 'Is my portfolio diversified?' after describing these holdings, or paste: " + ", ".join([f"{r['Symbol']} ({r['Shares']} shares)" for r in rows]))


def main():
    """Main app entry."""
    st.sidebar.title("📊 AI Finance Assistant")
    st.sidebar.caption("Your personalized financial education partner")
    st.sidebar.divider()

    page = st.sidebar.radio(
        "Navigate",
        ["💬 Chat", "📈 Market Overview", "📊 Portfolio Dashboard"],
    )
    st.sidebar.divider()
    st.sidebar.markdown("""
    **Disclaimer**  
    This app provides educational information only. It does not constitute financial, investment, tax, or legal advice. Always consult qualified professionals before making financial decisions.
    """)

    if page == "💬 Chat":
        render_chat()
    elif page == "📈 Market Overview":
        render_market_overview()
    else:
        render_portfolio_dashboard()


if __name__ == "__main__":
    main()
