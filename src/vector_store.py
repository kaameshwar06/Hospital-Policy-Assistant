"""
Hospital Policy Assistant — Chroma Vector Store

Manages the Chroma persistent vector database.
Handles document storage, retrieval, and collection management.
"""

import logging

from langchain_chroma import Chroma
from langchain_core.documents import Document

from src.config import settings
from src.embeddings import get_embedding_model

logger = logging.getLogger(__name__)

# Module-level cache for the vector store
_vector_store: Chroma | None = None


def get_vector_store() -> Chroma:
    """
    Get or create the Chroma vector store instance.

    Configuration (from CONTEXT.md):
      - persist_directory: ./chroma_db
      - collection_name: hospital_policies
      - Auto-persists (no manual .persist() needed in latest Chroma)

    Returns:
        Initialized Chroma vector store.
    """
    global _vector_store

    if _vector_store is None:
        logger.info(
            f"Initializing Chroma vector store "
            f"(collection: {settings.chroma_collection}, "
            f"persist: {settings.chroma_persist_dir})"
        )
        _vector_store = Chroma(
            collection_name=settings.chroma_collection,
            embedding_function=get_embedding_model(),
            persist_directory=str(settings.chroma_persist_path),
        )
        logger.info("Chroma vector store initialized.")

    return _vector_store


def add_documents(documents: list[Document]) -> list[str]:
    """
    Add documents (chunks) to the Chroma vector store.

    Performs duplicate detection using chunk_id metadata to prevent
    re-ingesting the same content.

    Args:
        documents: List of Document chunks with enriched metadata.

    Returns:
        List of IDs for the added documents.
    """
    if not documents:
        logger.warning("No documents to add.")
        return []

    store = get_vector_store()

    # Extract existing chunk_ids from the collection for dedup
    existing_ids = set()
    try:
        collection = store._collection
        existing_data = collection.get()
        if existing_data and existing_data.get("metadatas"):
            for meta in existing_data["metadatas"]:
                if meta and "chunk_id" in meta:
                    existing_ids.add(meta["chunk_id"])
    except Exception as e:
        logger.debug(f"Could not check for duplicates: {e}")

    # Filter out duplicates
    new_docs = []
    for doc in documents:
        chunk_id = doc.metadata.get("chunk_id", "")
        if chunk_id not in existing_ids:
            new_docs.append(doc)
        else:
            logger.debug(f"Skipping duplicate chunk: {chunk_id}")

    if not new_docs:
        logger.info("All documents already exist in the store. Nothing to add.")
        return []

    logger.info(f"Adding {len(new_docs)} new chunks to Chroma (skipped {len(documents) - len(new_docs)} duplicates)...")

    # Use chunk_id as the document ID in Chroma
    ids = [doc.metadata["chunk_id"] for doc in new_docs]
    store.add_documents(documents=new_docs, ids=ids)

    logger.info(f"Successfully added {len(new_docs)} chunks.")
    return ids


def get_collection_stats() -> dict:
    """
    Get statistics about the current Chroma collection.

    Returns:
        Dictionary with collection stats (count, name, etc.)
    """
    store = get_vector_store()
    try:
        collection = store._collection
        count = collection.count()
        return {
            "collection_name": settings.chroma_collection,
            "total_chunks": count,
            "persist_directory": str(settings.chroma_persist_path),
        }
    except Exception as e:
        logger.error(f"Failed to get collection stats: {e}")
        return {
            "collection_name": settings.chroma_collection,
            "total_chunks": 0,
            "error": str(e),
        }


def reset_collection() -> None:
    """
    Delete all documents from the Chroma collection.
    Useful for re-ingestion or testing.
    """
    global _vector_store
    store = get_vector_store()
    try:
        collection = store._collection
        # Get all IDs and delete them
        all_data = collection.get()
        if all_data and all_data.get("ids"):
            collection.delete(ids=all_data["ids"])
            logger.info(f"Deleted {len(all_data['ids'])} documents from collection.")
        _vector_store = None  # Force re-initialization
    except Exception as e:
        logger.error(f"Failed to reset collection: {e}")
        raise
