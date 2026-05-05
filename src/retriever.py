"""
Hospital Policy Assistant — Retrieval Logic

Wraps Chroma's similarity search with configurable top-k.
Formats retrieved documents for the LLM context window.
"""

import logging

from langchain_core.documents import Document

from src.config import settings
from src.vector_store import get_vector_store

logger = logging.getLogger(__name__)


def retrieve_relevant_chunks(query: str, k: int | None = None) -> list[Document]:
    """
    Retrieve the most relevant document chunks for a query.

    Uses Chroma similarity search with top-k retrieval (default k=3).

    Args:
        query: User's question.
        k: Number of chunks to retrieve. Defaults to settings.retrieval_k.

    Returns:
        List of the most relevant Document chunks with metadata.
    """
    if not query or not query.strip():
        logger.warning("Empty query received.")
        return []

    k = k or settings.retrieval_k
    store = get_vector_store()

    logger.info(f"Retrieving top-{k} chunks for: '{query[:80]}...'")
    results = store.similarity_search(query, k=k)
    logger.info(f"  → Retrieved {len(results)} chunks")

    for i, doc in enumerate(results):
        logger.debug(
            f"  Chunk {i+1}: source={doc.metadata.get('source_file', 'N/A')}, "
            f"page={doc.metadata.get('page_number', 'N/A')}, "
            f"section={doc.metadata.get('section', 'N/A')}"
        )

    return results


def format_context(documents: list[Document]) -> str:
    """
    Format retrieved documents into a context string for the LLM.

    Each chunk is clearly delimited with source attribution
    so the LLM can reference specific documents and pages.

    Args:
        documents: List of retrieved Document chunks.

    Returns:
        Formatted context string.
    """
    if not documents:
        return "No relevant information was found in the knowledge base."

    context_parts = []
    for i, doc in enumerate(documents, 1):
        source = doc.metadata.get("source_file", "Unknown")
        page = doc.metadata.get("page_number", "N/A")
        section = doc.metadata.get("section", "Unknown")

        context_parts.append(
            f"--- Source {i}: {source} (Page {page}, Section: {section}) ---\n"
            f"{doc.page_content}\n"
        )

    return "\n".join(context_parts)
