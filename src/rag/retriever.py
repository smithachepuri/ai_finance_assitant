from langchain_openai import OpenAIEmbeddings
from langchain_chroma.vectorstores import Chroma
from config.settings import OPENAI_API_KEY

class ChromaRetrieverWrapper:
    def __init__(self, persist_dir="vector_db_chroma", k=5):
        self.embeddings = OpenAIEmbeddings(openai_api_key=OPENAI_API_KEY)
        self.vectordb = Chroma(
            persist_directory=persist_dir,
            embedding_function=self.embeddings
        )
        self.k = k

    def retrieve(self, query):
        # prefer the official method if available
        try:
            return self.vectordb.as_retriever(search_kwargs={"k": self.k}).get_relevant_documents(query)
        except AttributeError:
            # fallback to raw similarity search
            return self.vectordb.similarity_search(query, k=self.k)

def get_chroma_retriever(k=5):
    return ChromaRetrieverWrapper(k=k)
