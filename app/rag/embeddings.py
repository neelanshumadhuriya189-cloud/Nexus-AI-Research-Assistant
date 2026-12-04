from langchain_huggingface import HuggingFaceEmbeddings

from app.config import settings


def get_embeddings():
    """Load and return the configured Hugging Face embedding model."""

    return HuggingFaceEmbeddings(
        model_name=settings.EMBEDDING_MODEL,
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True}
    )


embeddings = get_embeddings()
