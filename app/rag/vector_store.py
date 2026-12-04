from langchain_chroma import Chroma
from langchain_core.documents import Document

from app.config import settings
from app.rag.embeddings import embeddings


def create_vector_store(documents: list[Document] | None = None):
    """Create or load the Nexus Chroma vector database."""

    vector_store = Chroma(
        collection_name="nexus_documents",
        embedding_function=embeddings,
        persist_directory=settings.CHROMA_DB_PATH,
    )

    if documents:
        vector_store.add_documents(documents)

    return vector_store
