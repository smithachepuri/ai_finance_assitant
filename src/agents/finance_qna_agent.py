from typing import Optional
from urllib import response

from langchain_openai import OpenAI
from config.settings import OPENAI_API_KEY

from rag.retriever import get_chroma_retriever
from src.agents.base_agent import BaseAgent


class FinanceQnAAgent(BaseAgent):
    """
    Finance Q&A Agent that performs RAG using a retriever + LLM.
    """

    def __init__(self):
        self.retriever = get_chroma_retriever(k=5)

        # Use OpenAI LLM for generation
        self.llm = OpenAI(openai_api_key=OPENAI_API_KEY, temperature=0.2)

    def can_handle(self, user_input: str) -> bool:
        text = user_input.lower()
        keywords = [
            "what", "explain", "define", "how to", "why",
            "financial", "investment", "loan", "interest"
        ]
        return any(kw in text for kw in keywords)

    def handle(self, user_input: str, context: Optional[dict] = None) -> str:
        """
        Perform retrieval then generation.
        """

        # Retrieve relevant documents from Chroma
        retriever = self.retriever
        #docs = retriever.vectordb.similarity_search(user_input, k=retriever.k)
        docs = retriever.get_relevant_documents(user_input)


        # Prepare a simple prompt: include retrieved text before asking the LLM
        context_text = "\n\n---\n\n".join([doc.page_content for doc in docs])
        question = user_input.strip()

        prompt = (
            f"You are a financial assistant. Answer the question based on the context below.\n\n"
            f"Context:\n{context_text}\n\n"
            f"Question: {question}\n\n"
            f"If the answer is not in the context, answer briefly on finance topics."
        )

        response = self.llm.invoke(prompt)
        

        # Format answer with sources
        answer_text = response.choices[0].message["content"] if hasattr(response, "choices") else str(response)
        #answer_text = response.text.strip() if hasattr(response, "text") else str(response)

        if docs:
            answer_text += "\n\nSources:\n"
            for doc in docs:
                meta = doc.metadata
                title = meta.get("title", "<no title>")
                source = meta.get("source", "")
                answer_text += f"- {title} ({source})\n"

        return answer_text
