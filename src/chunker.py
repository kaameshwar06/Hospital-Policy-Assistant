"""
Hospital Policy Assistant — Text Chunking & Metadata Enrichment

Splits documents into semantic chunks using RecursiveCharacterTextSplitter.
Enriches each chunk with metadata for traceability and retrieval filtering.
"""

import logging
import re
import uuid
from pathlib import Path

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

from src.config import settings

logger = logging.getLogger(__name__)

# Custom separators — prioritize paragraph/sentence boundaries
# to preserve semantic structure (per CONTEXT.md requirements)
SEPARATORS = [
    "\n\n",  # Paragraph breaks first
    "\n",    # Line breaks
    ". ",    # Sentence boundaries
    "; ",    # Clause boundaries
    ", ",    # Comma boundaries
    " ",     # Word boundaries
    "",      # Character-level (last resort)
]


def create_text_splitter() -> RecursiveCharacterTextSplitter:
    """
    Create a text splitter configured per CONTEXT.md specs.

    Config:
      - chunk_size: 700 (balances precision and context)
      - chunk_overlap: 100 (prevents context fragmentation)
      - Separators ordered to respect semantic structure
    """
    return RecursiveCharacterTextSplitter(
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,
        separators=SEPARATORS,
        length_function=len,
        is_separator_regex=False,
    )


def detect_section(text: str) -> str:
    """
    Attempt to detect the section heading from chunk text.

    Looks for common heading patterns at the start of text:
      - Lines in ALL CAPS
      - Lines starting with numbers (e.g., "1. Introduction")
      - Lines that are short and standalone (likely headings)

    Returns:
        Detected section name, or "Unknown" if not found.
    """
    lines = text.strip().split("\n")
    for line in lines[:3]:  # Check first 3 lines only
        line = line.strip()
        if not line:
            continue
        # Pattern: Numbered heading (e.g., "1. Introduction", "2.1 Scope")
        if re.match(r"^\d+[\.\)]\s+\w+", line) and len(line) < 100:
            return line
        # Pattern: ALL CAPS heading
        if line.isupper() and len(line) < 100:
            return line
        # Pattern: Title Case short line (likely a heading)
        if line.istitle() and len(line) < 80 and len(line.split()) < 10:
            return line
    return "Unknown"


def enrich_metadata(
    chunks: list[Document], source_filename: str
) -> list[Document]:
    """
    Enrich each chunk with required metadata fields.

    Per CONTEXT.md, each chunk MUST include:
      - source_file: filename of the source PDF
      - page_number: original page number (1-indexed for display)
      - chunk_id: unique identifier (UUID)
      - section: detected section heading (best-effort)

    Args:
        chunks: List of Document chunks from text splitting.
        source_filename: Original PDF filename.

    Returns:
        Chunks with enriched metadata.
    """
    enriched = []
    for i, chunk in enumerate(chunks):
        # Skip empty or whitespace-only chunks
        if not chunk.page_content.strip():
            logger.debug(f"Skipping empty chunk {i}")
            continue

        # Build enriched metadata
        chunk.metadata["source_file"] = source_filename
        chunk.metadata["page_number"] = chunk.metadata.get("page", 0) + 1  # 1-indexed
        chunk.metadata["chunk_id"] = str(uuid.uuid4())
        chunk.metadata["section"] = detect_section(chunk.page_content)

        enriched.append(chunk)

    return enriched


def chunk_documents(documents: list[Document]) -> list[Document]:
    """
    Split documents into chunks and enrich with metadata.

    This is the main entry point for the chunking pipeline:
      1. Group pages by source file
      2. Split each group into chunks
      3. Enrich with metadata
      4. Filter empty chunks

    Args:
        documents: List of Document objects (one per PDF page).

    Returns:
        List of enriched, chunked Document objects.
    """
    if not documents:
        logger.warning("No documents to chunk.")
        return []

    splitter = create_text_splitter()
    all_chunks: list[Document] = []

    # Group documents by source file for proper metadata handling
    source_groups: dict[str, list[Document]] = {}
    for doc in documents:
        source = doc.metadata.get("source", "unknown")
        source_groups.setdefault(source, []).append(doc)

    for source_path, pages in source_groups.items():
        source_filename = Path(source_path).name
        logger.info(f"Chunking {source_filename} ({len(pages)} pages)...")

        # Split pages into chunks
        chunks = splitter.split_documents(pages)

        # Enrich metadata
        enriched = enrich_metadata(chunks, source_filename)
        all_chunks.extend(enriched)

        logger.info(f"  → Generated {len(enriched)} chunks from {source_filename}")

    logger.info(f"Total chunks generated: {len(all_chunks)}")
    return all_chunks
