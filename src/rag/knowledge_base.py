"""RAG knowledge base service with ChromaDB."""

import json
import logging
from pathlib import Path
from typing import Any

from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings
from langchain_community.vectorstores import Chroma
from langchain_text_splitters import RecursiveCharacterTextSplitter

from src.core.config import CHROMA_PERSIST_DIR, KNOWLEDGE_BASE_DIR, RAG_TOP_K

logger = logging.getLogger(__name__)


class KnowledgeBaseService:
    """Manages financial knowledge base with semantic search."""

    def __init__(
        self,
        embeddings: Embeddings,
        persist_directory: Path = CHROMA_PERSIST_DIR,
        collection_name: str = "finance_education",
    ):
        self.embeddings = embeddings
        self.persist_directory = Path(persist_directory)
        self.collection_name = collection_name
        self._vectorstore: Chroma | None = None
        self._text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            length_function=len,
            separators=["\n\n", "\n", ". ", " ", ""],
        )

    @property
    def vectorstore(self) -> Chroma:
        """Lazy-load vector store."""
        if self._vectorstore is None:
            self._vectorstore = Chroma(
                collection_name=self.collection_name,
                embedding_function=self.embeddings,
                persist_directory=str(self.persist_directory),
            )
        return self._vectorstore

    def add_documents(self, documents: list[Document]) -> list[str]:
        """Add documents to the knowledge base."""
        chunks = self._text_splitter.split_documents(documents)
        ids = self.vectorstore.add_documents(chunks)
        logger.info("Added %d chunks to knowledge base", len(ids))
        return ids

    def add_from_jsonl(self, filepath: Path) -> int:
        """Load articles from JSONL file and add to knowledge base."""
        documents = []
        with open(filepath) as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                obj = json.loads(line)
                content = obj.get("content", "")
                metadata = {
                    "source": obj.get("source", "unknown"),
                    "category": obj.get("category", "general"),
                    "title": obj.get("title", ""),
                }
                documents.append(Document(page_content=content, metadata=metadata))

        if documents:
            self.add_documents(documents)
        return len(documents)

    def search(
        self,
        query: str,
        k: int = RAG_TOP_K,
        category: str | None = None,
    ) -> list[Document]:
        """Semantic search with optional category filter."""
        filter_dict = {"category": category} if category else None

        try:
            results = self.vectorstore.similarity_search(
                query, k=k, filter=filter_dict
            )
            return results
        except Exception as e:
            logger.exception("Search failed: %s", e)
            return []

    def search_with_scores(
        self,
        query: str,
        k: int = RAG_TOP_K,
    ) -> list[tuple[Document, float]]:
        """Search with similarity scores for filtering."""
        try:
            return self.vectorstore.similarity_search_with_relevance_scores(
                query, k=k
            )
        except Exception as e:
            logger.exception("Search with scores failed: %s", e)
            return []

    def get_context_for_rag(self, query: str, k: int = RAG_TOP_K) -> str:
        """Get formatted context string for RAG prompt."""
        docs = self.search(query, k=k)
        if not docs:
            return "No relevant articles found in the knowledge base."

        context_parts = []
        for i, doc in enumerate(docs, 1):
            source = doc.metadata.get("source", "Unknown")
            title = doc.metadata.get("title", "")
            context_parts.append(
                f"[{i}] Source: {source} | Title: {title}\n{doc.page_content}"
            )

        return "\n\n---\n\n".join(context_parts)

    def get_sources_for_citation(self, query: str, k: int = RAG_TOP_K) -> list[str]:
        """Get unique source attributions for citations."""
        docs = self.search(query, k=k)
        sources = []
        seen = set()
        for doc in docs:
            src = doc.metadata.get("source", "Knowledge Base")
            if src not in seen:
                seen.add(src)
                title = doc.metadata.get("title", "")
                sources.append(f"{title}" if title else src)
        return sources
