from rag.retriever import get_chroma_retriever
from config.settings import DB_PATH


def test_retriever_basic():
    retriever = get_chroma_retriever()
    docs = retriever.retrieve("What is inflation?")
    assert isinstance(docs, list)
