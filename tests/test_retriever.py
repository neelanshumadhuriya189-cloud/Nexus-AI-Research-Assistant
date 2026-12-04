from langchain_core.documents import Document

from app.rag.vector_store import create_vector_store
from app.rag.retriever import retrieve_documents


def test_retrieve_documents():
    documents = [
        Document(
            page_content="Python is a programming language.",
            metadata={"source": "test"}
        ),
        Document(
            page_content="Machine learning uses data to train models.",
            metadata={"source": "test"}
        )
    ]

    vector_store = create_vector_store(documents)

    results = retrieve_documents("What is Python?")

    assert len(results) > 0
    assert isinstance(results[0], Document)
    