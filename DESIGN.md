# Technical Design: AI Finance Assistant

## System Architecture Decisions

### Layered Structure

The codebase follows a prescribed layout: **agents**, **core**, **data**, **rag**, **web_app**, **utils**, **workflow**. This separates:

- **Domain logic** (agents, workflow) from **infrastructure** (data, rag, core).
- **Configuration and models** (core) from **orchestration** (workflow) and **UI** (web_app).

Rationale: clear boundaries make testing and swapping implementations (e.g., different vector store or LLM provider) easier without touching agent or workflow logic.

### Configuration: YAML + Environment

- **config.yaml** holds default paths, LLM defaults, RAG and market-data settings.
- **Environment variables** override YAML (e.g. `OPENAI_API_KEY`, `LLM_PROVIDER`, `RAG_TOP_K`).
- **.env** (from `.env.example`) is used for secrets and local overrides; `python-dotenv` loads it.

This supports 12-factor style: defaults in repo, secrets and env-specific values in env.

### LLM and Embeddings

- **core/llm_factory.py** returns a single LLM instance (OpenAI, Google, or Anthropic) based on `LLM_PROVIDER`.
- Embeddings for RAG default to OpenAI when `OPENAI_API_KEY` is set; otherwise fallback to HuggingFace (e.g. `all-MiniLM-L6-v2`) to avoid mandatory API usage for local dev.

---

## Agent Communication Protocols

### Query Flow

1. **Router** (agents/router.py): User message → LLM → JSON `{ primary_agent, confidence }`. Only one primary agent per turn.
2. **Workflow** (workflow/graph.py): Runs in order: **route → rag → market → agent**.
3. **RAG node**: Retrieves context from the knowledge base for the user query.
4. **Market node**: Optionally fetches market data (e.g. when primary agent is market_analysis or query mentions stocks/prices).
5. **Agent node**: Selected agent receives `query`, `rag_context`, and `market_context`; returns a single response with optional disclaimer.

### Agent Contract

- Each agent extends **BaseAgent** (agents/base.py): implements `get_system_prompt()`, uses `respond(query, context, include_disclaimer)`.
- **Input**: `query` (str), `context` (str, concatenation of RAG + market).
- **Output**: dict with `content`, `agent_name`, `sources`, `citations`, `success`; disclaimer appended when `include_disclaimer=True`.

Agents do not call each other; the workflow passes shared context so each agent is stateless per request.

### Router Contract

- **Input**: LLM, user query (str).
- **Output**: `{ "primary_agent": "<name>", "confidence": float }`.
- Allowed agent names: `finance_qa`, `portfolio_analysis`, `market_analysis`, `goal_planning`, `news_synthesizer`, `tax_education`. Invalid names fall back to `finance_qa`.

---

## RAG Implementation Details

### Pipeline

1. **Ingestion** (scripts/build_knowledge_base.py): Curated articles → JSONL → `Document` objects → **RecursiveCharacterTextSplitter** (chunk size 1000, overlap 200) → ChromaDB with metadata `source`, `category`, `title`.
2. **Runtime** (workflow): For each user query, **rag** node calls `KnowledgeBaseService.get_context_for_rag(query, k=RAG_TOP_K)` and `get_sources_for_citation(query, k=RAG_TOP_K)`.
3. **Retrieval**: ChromaDB `similarity_search` (and optionally `similarity_search_with_relevance_scores`). No explicit similarity threshold in the main path; filtering can be added via `RAG_SIMILARITY_THRESHOLD` in config if needed.
4. **Context format**: Concatenation of `[n] Source: ... | Title: ...\n{content}` for each chunk, separated by `\n\n---\n\n`. Citations are derived from the same top-k docs.

### Embeddings and Vector Store

- **Vector store**: ChromaDB, persisted under `CHROMA_PERSIST_DIR` (default `./chroma_db`).
- **Collection**: `finance_education` (configurable via config.yaml `rag.collection_name`).
- **Embeddings**: Same as in workflow (OpenAI if key set, else HuggingFace). Build script uses the same provider logic so that dev and prod embeddings are consistent.

### Performance Considerations

- **Caching**: Market data uses an in-memory TTL cache (`MARKET_DATA_CACHE_TTL` seconds) to limit yFinance calls.
- **RAG**: Single batch retrieval per query; no reranking or multi-step retrieval in the current design. Increasing `RAG_TOP_K` improves recall but adds token usage and latency.
- **Streamlit**: `@st.cache_resource` for assistant and market service so that repeated runs reuse the same graph and service instances.

---

## Error Handling and Logging

- **utils/errors.py**: Custom exceptions (`FinanceAssistantError`, `ConfigurationError`, `LLMError`, `RAGError`, `MarketDataError`) for clearer error handling and optional logging.
- **utils/logging_config.py**: `setup_logging(level, format_string)` and `get_logger(name)` for consistent log format; level/format can be driven by config in the future.
- Agents catch exceptions in `respond()` and return a user-facing message with `success: False` instead of raising.
- Services (market_data, knowledge_base) log failures and return structured error info (e.g. `{"error": "...", "price": None}`) where applicable.

---

## Optional Extensions

- **Docker**: Add a `Dockerfile` and optional `docker-compose.yml` for running the Streamlit app and, if needed, a separate service for the knowledge-base build.
- **Sample data**: `data/knowledge_base/articles.jsonl` is produced by `build_knowledge_base.py`; the script’s `create_articles()` can be extended or replaced with external JSONL for testing.
- **Benchmarks**: Add a small script or pytest plugin that runs a fixed set of queries and records latency and token usage for regression/performance tracking.
