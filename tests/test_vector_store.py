from langchain_core.documents import Document

from app.rag.vector_store import create_vector_store


def test_vector_store_add_and_retrieve():
    documents = [
        Document(
            page_content="Nexus is an AI research and decision intelligence platform.",
            metadata={"source": "test"}
        )
    ]

    vector_store = create_vector_store(documents)

    results = vector_store.similarity_search("What is Nexus?", k=1)

    assert len(results) == 1
    assert "Nexus" in results[0].page_content
    