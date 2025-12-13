from src.rag.retriever import get_chroma_retriever

def test_retriever_basic():
    retriever = get_chroma_retriever(persist_directory=None)
    docs = retriever.get_relevant_documents("What is inflation?")
    assert isinstance(docs, list)
