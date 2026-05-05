"""
Hospital Policy Assistant — PDF Document Loader

Loads PDF files using LangChain's PyPDFLoader.
Supports single-file and batch directory loading.
Preserves source metadata (filename, page number).
"""

import logging
from pathlib import Path

from langchain_community.document_loaders import PyPDFLoader
from langchain_core.documents import Document

from src.config import settings

logger = logging.getLogger(__name__)


def load_single_pdf(file_path: str | Path) -> list[Document]:
    """
    Load a single PDF file and return a list of Document objects.

    Each page becomes a separate Document with metadata:
      - source: full file path
      - page: zero-indexed page number

    Args:
        file_path: Path to the PDF file.

    Returns:
        List of Document objects, one per page.
    """
    file_path = Path(file_path)
    if not file_path.exists():
        raise FileNotFoundError(f"PDF not found: {file_path}")
    if not file_path.suffix.lower() == ".pdf":
        raise ValueError(f"Not a PDF file: {file_path}")

    logger.info(f"Loading PDF: {file_path.name}")
    loader = PyPDFLoader(str(file_path))
    documents = loader.load()
    logger.info(f"  → Loaded {len(documents)} pages from {file_path.name}")
    return documents


def load_pdfs_from_directory(directory: str | Path | None = None) -> list[Document]:
    """
    Load all PDF files from a directory.

    Args:
        directory: Path to directory containing PDFs.
                   Defaults to settings.pdf_directory.

    Returns:
        List of Document objects from all PDFs.
    """
    directory = Path(directory) if directory else settings.pdf_directory_path

    if not directory.exists():
        logger.warning(f"PDF directory does not exist: {directory}")
        directory.mkdir(parents=True, exist_ok=True)
        logger.info(f"Created PDF directory: {directory}")
        return []

    # Find all PDF files in the directory
    pdf_files = sorted(directory.glob("*.pdf"))
    if not pdf_files:
        logger.warning(f"No PDF files found in {directory}")
        return []

    logger.info(f"Found {len(pdf_files)} PDF file(s) in {directory}")
    all_documents: list[Document] = []

    for pdf_file in pdf_files:
        try:
            docs = load_single_pdf(pdf_file)
            all_documents.extend(docs)
        except Exception as e:
            logger.error(f"Failed to load {pdf_file.name}: {e}")
            continue

    logger.info(f"Total pages loaded: {len(all_documents)}")
    return all_documents
