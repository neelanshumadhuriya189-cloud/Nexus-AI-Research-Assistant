
from langchain_ollama import ChatOllama

from app.config import settings


def get_llm():
    """Create and return the configured local language model."""
    return ChatOllama(
        model=settings.LLM_MODEL,
        base_url=settings.OLLAMA_BASE_URL,
        temperature=0.2,
        num_ctx=4096,
        num_predict=700,
    )


llm = get_llm()

