"""Tests for knowledge base service."""

import pytest
import tempfile
from pathlib import Path

try:
    from langchain_core.embeddings import FakeEmbeddings
except ImportError:
    from langchain_community.embeddings import FakeEmbeddings
from langchain_core.documents import Document

from src.rag.knowledge_base import KnowledgeBaseService


@pytest.fixture
def kb_service(fake_embeddings):
    """Knowledge base with temp directory."""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield KnowledgeBaseService(
            embeddings=fake_embeddings,
            persist_directory=Path(tmpdir),
        )


def test_add_and_search(kb_service):
    """Documents can be added and retrieved."""
    docs = [
        Document(page_content="Stocks represent ownership in a company.", metadata={"source": "test", "category": "investing", "title": "Stocks"}),
        Document(page_content="Bonds are loans to companies or governments.", metadata={"source": "test", "category": "investing", "title": "Bonds"}),
    ]
    kb_service.add_documents(docs)
    results = kb_service.search("What are stocks?")
    assert len(results) >= 1
    assert "ownership" in results[0].page_content or "Stocks" in str(results)


def test_get_context_for_rag(kb_service):
    """get_context_for_rag returns formatted string."""
    docs = [
        Document(page_content="Compound interest grows over time.", metadata={"source": "test", "category": "general", "title": "Compound"}),
    ]
    kb_service.add_documents(docs)
    context = kb_service.get_context_for_rag("compound interest")
    assert isinstance(context, str)
    assert len(context) > 0


def test_empty_search_returns_empty(kb_service):
    """Search on empty KB returns empty list."""
    results = kb_service.search("anything")
    assert results == []
