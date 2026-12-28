from pathlib import Path

from dotenv import load_dotenv

from src.data_loader import load_jsonl
from src.search import RAGSearch
from src.vectorstore import FaissVectorStore


def main() -> None:
    project_dir = Path(__file__).resolve().parent
    load_dotenv(project_dir / ".env")
    documents = load_jsonl(project_dir / "data" / "books.jsonl")
    if not documents:
        raise RuntimeError("No documents found under the project's data directory.")

    store = FaissVectorStore(str(project_dir / "faiss_store"))
    store.build_from_documents(documents)

    query = "What is the average rating and publication year of The Hunger Games?"
    print("Retrieved books:")
    for result in store.as_retriever(top_k=3)(query):
        print(f"- {result['metadata'].get('text', '')}")

    rag_search = RAGSearch(store)
    print("\nAnswer:")
    print(rag_search.search_and_summarize(query, top_k=3))


if __name__ == "__main__":
    main()
