from langchain_core.documents import Document
from app.rag.text_splitter import split_documents


def test_split_documents():
    text = "This is a test sentence. " * 200

    documents = [
        Document(
            page_content=text,
            metadata={"source": "test.pdf"}
        )
    ]

    chunks = split_documents(documents)

    assert len(chunks) > 1
    assert all(len(chunk.page_content) <= 1000 for chunk in chunks)
    assert chunks[0].metadata["source"] == "test.pdf"
    