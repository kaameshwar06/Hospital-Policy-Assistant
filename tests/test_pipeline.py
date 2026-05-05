"""
Hospital Policy Assistant — Pipeline Tests

Automated tests for the RAG pipeline.
"""

import pytest
from pathlib import Path
from langchain_core.documents import Document

from src.config import settings
from src.chunker import chunk_documents, detect_section
from src.vector_store import add_documents, get_collection_stats, reset_collection
from src.retriever import retrieve_relevant_chunks
from src.qa_chain import ask_question


@pytest.fixture(autouse=True)
def setup_teardown():
    """Reset the Chroma collection before and after each test."""
    # Ensure we use a test collection/directory so we don't nuke real data
    settings.chroma_collection = "test_hospital_policies"
    settings.chroma_persist_dir = "./test_chroma_db"
    
    reset_collection()
    yield
    reset_collection()


def test_section_detection():
    """Test that headings are correctly detected."""
    assert detect_section("1. Introduction\nThis is the intro.") == "1. Introduction"
    assert detect_section("EMERGENCY PROCEDURES\nRun.") == "EMERGENCY PROCEDURES"
    assert detect_section("This is just a normal sentence.\nNothing special.") == "Unknown"


def test_chunking_and_metadata():
    """Test chunker produces expected metadata."""
    doc = Document(
        page_content="POLICY 101\nThis is a test policy that is very short.",
        metadata={"source": "test_policy.pdf", "page": 0}
    )
    
    chunks = chunk_documents([doc])
    
    assert len(chunks) == 1
    assert chunks[0].metadata["source_file"] == "test_policy.pdf"
    assert chunks[0].metadata["page_number"] == 1
    assert chunks[0].metadata["section"] == "POLICY 101"
    assert "chunk_id" in chunks[0].metadata


def test_vector_store_ingestion_and_retrieval():
    """Test adding documents to Chroma and retrieving them."""
    docs = [
        Document(
            page_content="Employees get 20 days of paid leave per year.",
            metadata={"source_file": "leave.pdf", "page_number": 1, "chunk_id": "c1", "section": "Leave"}
        ),
        Document(
            page_content="In case of fire, use the stairs.",
            metadata={"source_file": "emergency.pdf", "page_number": 1, "chunk_id": "c2", "section": "Fire"}
        )
    ]
    
    # Ingest
    added_ids = add_documents(docs)
    assert len(added_ids) == 2
    
    # Check stats
    stats = get_collection_stats()
    assert stats["total_chunks"] == 2
    
    # Retrieve
    results = retrieve_relevant_chunks("How many days of leave do I get?", k=1)
    assert len(results) == 1
    assert "20 days" in results[0].page_content
    assert results[0].metadata["source_file"] == "leave.pdf"


def test_empty_query_handling():
    """Test how the QA chain handles empty queries."""
    result = ask_question("")
    assert "Please provide a question" in result["answer"]
    assert len(result["sources"]) == 0
