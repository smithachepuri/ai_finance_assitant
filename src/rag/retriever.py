from langchain_openai import OpenAIEmbeddings
from langchain_chroma import Chroma
from src.config.settings import OPENAI_API_KEY

def get_chroma_retriever(persist_directory: str = "vector_db_chroma", k: int = 5):
    """
    Return a Chroma retriever using a local vector store.
    If persist_directory is None, it will build an in-memory index.
    """

    # Initialize embeddings
    embeddings = OpenAIEmbeddings(openai_api_key=OPENAI_API_KEY)

    # Initialize Chroma for local use (no server)
    vectordb = Chroma(
        persist_directory=persist_directory,
        embedding_function=embeddings,
    )

    # Wrap in a retriever
    return vectordb.as_retriever(search_kwargs={"k": k})
