"""
Hospital Policy Assistant — API Routes

Defines FastAPI endpoints for ingestion and querying.
"""

import logging
from fastapi import APIRouter, HTTPException, BackgroundTasks

from api.schemas import QueryRequest, QueryResponse, IngestResponse
from src.document_loader import load_pdfs_from_directory
from src.chunker import chunk_documents
from src.vector_store import add_documents, get_collection_stats
from src.qa_chain import ask_question

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1")

@router.post("/ingest", response_model=IngestResponse)
async def ingest_documents():
    """
    Trigger the ingestion pipeline:
      1. Load all PDFs from data/pdfs/
      2. Chunk into smaller segments
      3. Generate embeddings
      4. Store in Chroma DB
    """
    try:
        logger.info("Starting ingestion process via API...")
        
        # 1. Load PDFs
        documents = load_pdfs_from_directory()
        if not documents:
            return IngestResponse(
                status="success",
                message="No PDFs found to ingest.",
                chunks_added=0,
                total_chunks_in_db=get_collection_stats().get("total_chunks", 0)
            )

        # 2. Chunk documents
        chunks = chunk_documents(documents)

        # 3. Add to vector store (embeddings are generated automatically here)
        added_ids = add_documents(chunks)
        
        # Get updated stats
        stats = get_collection_stats()

        return IngestResponse(
            status="success",
            message=f"Successfully ingested {len(added_ids)} new chunks.",
            chunks_added=len(added_ids),
            total_chunks_in_db=stats.get("total_chunks", 0)
        )

    except Exception as e:
        logger.error(f"Ingestion failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/query", response_model=QueryResponse)
async def query_knowledge_base(request: QueryRequest):
    """
    Ask a question against the hospital policy knowledge base.
    Returns a grounded answer and source attributions.
    """
    try:
        result = ask_question(request.question)
        
        return QueryResponse(
            answer=result["answer"],
            sources=result["sources"]
        )
        
    except Exception as e:
        logger.error(f"Query failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/health")
async def health_check():
    """Health check and DB stats."""
    return {
        "status": "healthy",
        "db_stats": get_collection_stats()
    }
