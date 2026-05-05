"""
Hospital Policy Assistant — API Schemas

Pydantic models for request/response validation.
"""

from pydantic import BaseModel, Field

class QueryRequest(BaseModel):
    """User query request body."""
    question: str = Field(..., description="The user's question about hospital policies.")

class SourceDocument(BaseModel):
    """Source attribution for a chunk."""
    source_file: str
    page_number: int | str
    section: str
    chunk_id: str

class QueryResponse(BaseModel):
    """Response containing the grounded answer and sources."""
    answer: str
    sources: list[SourceDocument]

class IngestResponse(BaseModel):
    """Response after ingesting documents."""
    status: str
    message: str
    chunks_added: int
    total_chunks_in_db: int
