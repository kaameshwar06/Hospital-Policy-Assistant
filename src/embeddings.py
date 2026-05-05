"""
Hospital Policy Assistant — Embedding Model

Initializes the HuggingFace embedding model (all-MiniLM-L6-v2).
Uses a module-level singleton to avoid reloading on every call.
"""

import logging

from langchain_huggingface import HuggingFaceEmbeddings

from src.config import settings

logger = logging.getLogger(__name__)

# Module-level cache for the embedding model
_embedding_model: HuggingFaceEmbeddings | None = None


def get_embedding_model() -> HuggingFaceEmbeddings:
    """
    Get or create the HuggingFace embedding model.

    Uses sentence-transformers/all-MiniLM-L6-v2 as specified in CONTEXT.md.
    The model is cached at module level (singleton) to avoid reloading.

    Returns:
        Initialized HuggingFaceEmbeddings instance.
    """
    global _embedding_model

    if _embedding_model is None:
        logger.info(f"Loading embedding model: {settings.embedding_model}")
        _embedding_model = HuggingFaceEmbeddings(
            model_name=settings.embedding_model,
            model_kwargs={"device": "cpu"},  # Use CPU for portability
            encode_kwargs={"normalize_embeddings": True},  # Better cosine similarity
        )
        logger.info("Embedding model loaded successfully.")

    return _embedding_model
