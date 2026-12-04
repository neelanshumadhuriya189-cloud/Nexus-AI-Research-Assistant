from app.rag.document_loader import load_pdf
from app.rag.text_splitter import split_documents
from app.rag.vector_store import create_vector_store


def ingest_pdf(file_path: str):
    """Load a PDF, split it into chunks, and store it in Chroma."""

    documents = load_pdf(file_path)
    chunks = split_documents(documents)
    vector_store = create_vector_store(chunks)

    return {
        "file_path": file_path,
        "pages_loaded": len(documents),
        "chunks_created": len(chunks),
        "vector_store": vector_store,
    }
