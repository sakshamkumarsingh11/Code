import os
from typing import Any

from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, SystemMessage


class RAGSearch:
    """Retrieve relevant document chunks and answer a question with Groq."""

    def __init__(self, vector_store: Any, model_name: str = "llama-3.1-8b-instant"):
        if not os.getenv("GROQ_API_KEY"):
            raise ValueError("Set GROQ_API_KEY in your environment to generate answers.")
        self.vector_store = vector_store
        self.llm = ChatGroq(model=model_name, temperature=0)

    def search_and_summarize(self, query: str, top_k: int = 3) -> str:
        results = self.vector_store.as_retriever(top_k=top_k)(query)
        if not results:
            return "No matching books were found."

        context = "\n\n".join(
            result["metadata"].get("text", "")
            for result in results
            if result.get("metadata")
        )
        response = self.llm.invoke(
            [
                SystemMessage(
                    content=(
                        "Answer the question using only the retrieved book records. "
                        "If the records do not contain the answer, say so."
                    )
                ),
                HumanMessage(content=f"Retrieved records:\n{context}\n\nQuestion: {query}"),
            ]
        )
        return str(response.content)
