from app.rag.vector_store import create_vector_store


def retrieve_documents(query: str, k: int = 4):
    """Retrieve the most relevant document chunks for a query."""

    vector_store = create_vector_store()

    results = vector_store.similarity_search(
        query=query,
        k=k
    )

    return results
