# AI Finance Assistant

A multi-agent AI system for personalized financial education. Built with LangGraph, RAG, and real-time market data integration.

## Features

- **Six Specialized Agents**: Finance Q&A, Portfolio Analysis, Market Analysis, Goal Planning, News Synthesizer, Tax Education
- **RAG-Enhanced Responses**: Grounded in a curated knowledge base of 50+ financial education articles
- **Real-Time Market Data**: yFinance integration with caching for stock quotes and indices
- **Conversational Interface**: Streamlit app with chat, portfolio dashboard, and market overview
- **Regulatory Compliance**: Clear disclaimers distinguishing education from financial advice
- **Configuration**: YAML + environment variables; proper error handling and logging

## Architecture Overview

```
ai_finance_assistant/
├── src/
│   ├── agents/       # Six specialized LLM agents + router
│   ├── core/         # Config (YAML/env), models, LLM factory
│   ├── data/         # Market data (yFinance, caching)
│   ├── rag/          # Knowledge base (ChromaDB, embeddings)
│   ├── web_app/      # Streamlit UI
│   ├── utils/        # Logging, error handling
│   └── workflow/     # LangGraph orchestration
├── tests/
├── scripts/          # build_knowledge_base.py
├── config.yaml       # Default configuration
├── requirements.txt
└── README.md
```

- **agents**: Query routing and domain agents (finance_qa, portfolio_analysis, market_analysis, goal_planning, news_synthesizer, tax_education).
- **core**: Configuration (loads `config.yaml`, overridden by env), Pydantic models, and LLM factory (OpenAI, Google, Anthropic).
- **data**: Market data service (quotes, indices, history) with TTL cache.
- **rag**: ChromaDB vector store, embeddings, and context retrieval for RAG.
- **workflow**: LangGraph pipeline: route → rag → market → agent.
- **web_app**: Streamlit chat, market overview, and portfolio dashboard.

### End-to-end workflow diagram

![System architecture](docs/architecture.png)

*Figure: System architecture. The Streamlit app sends each question into a four-step LangGraph workflow, backed by the ChromaDB knowledge base, yFinance market data, and six specialist agents.*

![Architecture and workflow](docs/architecture-workflow.png)

*Figure: End-to-end flow from user query through Streamlit, LangGraph workflow (Route → RAG → Market → Agent), and back to the user.*

```mermaid
flowchart LR
    subgraph Client
        U[User]
    end
    subgraph Web
        UI[Streamlit App]
    end
    subgraph Workflow["LangGraph workflow"]
        R[Route]
        RAG[RAG]
        M[Market]
        A[Agent]
    end
    subgraph Services
        KB[(Knowledge Base)]
        MD[Market Data]
    end
    U -->|query| UI
    UI -->|invoke| R
    R -->|primary_agent| RAG
    RAG -->|context| KB
    RAG --> M
    M -->|quotes/indices| MD
    M --> A
    A -->|response| UI
    UI -->|answer + disclaimer| U
```

**Pipeline (linear):**

```mermaid
flowchart LR
    A[User query] --> B[Route]
    B --> C[RAG]
    C --> D[Market]
    D --> E[Agent]
    E --> F[Response]
```

**Sequence (per query):**

1. **User** sends a question via the Streamlit chat.
2. **Route**: LLM classifies the query → one primary agent (`finance_qa`, `market_analysis`, `tax_education`, etc.).
3. **RAG**: Retrieval from ChromaDB (top-k chunks) → `rag_context` + `sources` for citations.
4. **Market**: If the query is market-related or mentions symbols, fetch live quotes/indices → `market_context`; otherwise skip.
5. **Agent**: The chosen agent gets `query` + `rag_context` + `market_context`, calls the LLM, appends the regulatory disclaimer, returns `content` and `agent_name`.
6. **Response** is shown in the UI with optional source citations.

### Detailed architecture

#### System design

- **Layered structure**: Domain logic (agents, workflow) is separate from infrastructure (data, rag, core). Configuration and models live in **core**; orchestration in **workflow**; UI in **web_app**. This keeps swapping LLM provider or vector store possible without changing agent code.
- **Configuration**: `config.yaml` holds default paths, LLM model names, RAG and market settings. Environment variables (e.g. `OPENAI_API_KEY`, `LLM_PROVIDER`, `RAG_TOP_K`) override YAML. `.env` is used for secrets (loaded via `python-dotenv`).
- **LLM & embeddings**: **core/llm_factory** returns one LLM (OpenAI, Google, or Anthropic) from `LLM_PROVIDER`. RAG embeddings use OpenAI when the key is set; otherwise a local HuggingFace model (e.g. `all-MiniLM-L6-v2`) so the app can run without an API key for dev.

#### Query flow and agent protocols

- **Router** (`agents/router.py`): User message → LLM → JSON `{ "primary_agent": "<name>", "confidence": 0.0–1.0 }`. Only one primary agent per turn. Valid names: `finance_qa`, `portfolio_analysis`, `market_analysis`, `goal_planning`, `news_synthesizer`, `tax_education`; invalid names fall back to `finance_qa`.
- **Workflow** runs in order: **route → rag → market → agent**. Each node updates shared state; the agent node produces the final response.
- **Agent contract**: Every agent extends **BaseAgent**, implements `get_system_prompt()`, and exposes `respond(query, context, include_disclaimer)`. Input: `query` (str) and `context` (RAG + market concatenated). Output: dict with `content`, `agent_name`, `sources`, `citations`, `success`; disclaimer is appended when requested. Agents are stateless per request and do not call each other.

#### RAG pipeline

- **Ingestion** (scripts/build_knowledge_base.py): Curated articles → JSONL → LangChain `Document` → **RecursiveCharacterTextSplitter** (chunk 1000, overlap 200) → ChromaDB with metadata `source`, `category`, `title`.
- **Runtime**: For each query, the RAG node calls `KnowledgeBaseService.get_context_for_rag(query, k=RAG_TOP_K)` and `get_sources_for_citation(query, k=RAG_TOP_K)`. ChromaDB `similarity_search` returns top-k chunks; context is formatted as `[n] Source: ... | Title: ...\n{content}` chunks separated by `---`. Citations come from the same top-k docs.
- **Vector store**: ChromaDB under `CHROMA_PERSIST_DIR`; collection `finance_education`. Embeddings align with the workflow (OpenAI or HuggingFace) so dev and prod are consistent.

#### Error handling and logging

- **utils/errors.py**: Custom exceptions (`FinanceAssistantError`, `ConfigurationError`, `LLMError`, `RAGError`, `MarketDataError`) for clearer handling and logging.
- **utils/logging_config.py**: `setup_logging(level, format_string)` and `get_logger(name)` for a consistent log format.
- Agents catch errors in `respond()` and return a user-facing message with `success: False` instead of raising. Services (market_data, knowledge_base) log failures and return structured error info (e.g. `{"error": "...", "price": None}`).

For more depth (performance notes, optional extensions), see [DESIGN.md](DESIGN.md).

## Setup Instructions

### 1. Python

Requires **Python 3.10–3.13** (3.14 not yet supported by chromadb/onnxruntime).

```bash
cd ai-finance-assistant
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configuration

- Copy `.env.example` to `.env` and set at least one LLM API key.
- Optional: edit `config.yaml` for paths, RAG, and market data defaults (env vars override YAML).

```bash
cp .env.example .env
# Edit .env: LLM_PROVIDER, OPENAI_API_KEY or GOOGLE_API_KEY or ANTHROPIC_API_KEY
```

### 3. Build Knowledge Base (one-time)

```bash
python scripts/build_knowledge_base.py
```

### 4. Run the App

```bash
streamlit run app.py
```

Or run the Streamlit module directly:

```bash
streamlit run src/web_app/app.py
```

## API / Usage

### Programmatic

```python
from src.workflow import create_assistant

assistant = create_assistant()
response = assistant.invoke("What is dollar-cost averaging?")
print(response["content"])
print(response["agent_name"])
```

### Market Data

```python
from src.data import MarketDataService

svc = MarketDataService()
quote = svc.get_quote("AAPL")
overview = svc.get_market_overview()
```

### RAG / Knowledge Base

```python
from src.rag import KnowledgeBaseService
from langchain_community.embeddings import HuggingFaceEmbeddings

emb = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
kb = KnowledgeBaseService(embeddings=emb)
context = kb.get_context_for_rag("tax-advantaged accounts", k=5)
```

## Configuration Reference

| Variable | Description |
|----------|-------------|
| `LLM_PROVIDER` | `OPENAI`, `GOOGLE`, or `ANTHROPIC` |
| `OPENAI_API_KEY` | Required if using OpenAI |
| `GOOGLE_API_KEY` | Required if using Gemini |
| `ANTHROPIC_API_KEY` | Required if using Claude |
| `ALPHA_VANTAGE_API_KEY` | Optional for enhanced market data |
| `CHROMA_PERSIST_DIR` | ChromaDB persistence path (default: `./chroma_db`) |
| `RAG_TOP_K` | Number of RAG chunks (default: 5) |
| `MARKET_DATA_CACHE_TTL` | Cache TTL in seconds (default: 300) |

Defaults can be set in `config.yaml`; environment variables override them.

## Running Tests

```bash
pytest tests/ -v
# With coverage:
pytest tests/ --cov=src --cov-report=term-missing
```

## Optional: MCP Server (Claude Desktop)

Add to Claude Desktop config (`~/Library/Application Support/Claude/claude_desktop_config.json`):

```json
{
  "mcpServers": {
    "finance-assistant": {
      "command": "python",
      "args": ["/path/to/ai-finance-assistant/mcp_server.py"]
    }
  }
}
```

Tools: `get_stock_quote`, `get_market_overview`, `ask_finance_question`

## Troubleshooting

- **"OPENAI_API_KEY not set"**: Ensure `.env` exists and contains the key for your chosen `LLM_PROVIDER`.
- **"No solution found when resolving dependencies"**: Use Python 3.10–3.13; chromadb/onnxruntime do not support 3.14 yet.
- **Knowledge base empty**: Run `python scripts/build_knowledge_base.py` once; ensure `data/knowledge_base` exists if you use custom articles.
- **Market data errors**: Check network; yFinance may rate-limit. Optional: set `ALPHA_VANTAGE_API_KEY` for an alternate source.
- **ChromaDB errors**: Ensure `CHROMA_PERSIST_DIR` is writable; delete the directory to rebuild the vector store.

## Disclaimer

This application provides educational information only. It does not constitute financial, investment, tax, or legal advice. Always consult qualified professionals before making financial decisions.
