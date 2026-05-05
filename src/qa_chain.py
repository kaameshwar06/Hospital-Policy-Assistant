"""
Hospital Policy Assistant — RAG QA Chain

Assembles the full Retrieval-Augmented Generation pipeline:
  query → retrieve chunks → format context → prompt LLM → parse output
"""

import logging
from langchain_core.documents import Document
from langchain_core.output_parsers import StrOutputParser

from src.llm import get_llm
from src.prompts import QA_PROMPT
from src.retriever import retrieve_relevant_chunks, format_context

logger = logging.getLogger(__name__)


def ask_question(question: str) -> dict:
    """
    Run the full RAG pipeline for a user question.

    Flow:
      1. Retrieve relevant chunks from Chroma (top-k)
      2. Format chunks into context string
      3. Build prompt with context + question
      4. Send to LLM
      5. Return answer + source documents

    Args:
        question: User's question string.

    Returns:
        Dict with "answer", "sources", and "context_used".
    """
    if not question or not question.strip():
        return {
            "answer": "Please provide a question.",
            "sources": [],
            "context_used": "",
        }

    logger.info(f"Processing question: '{question[:100]}'")

    # Step 1: Retrieve relevant chunks
    retrieved_docs = retrieve_relevant_chunks(question)

    # Step 2: Format context
    context = format_context(retrieved_docs)

    # Step 3: Build the chain and invoke
    llm = get_llm()
    chain = QA_PROMPT | llm | StrOutputParser()

    import time
    
    logger.info("Sending to LLM...")
    max_retries = 3
    answer = None
    last_error = None
    
    for attempt in range(max_retries):
        try:
            answer = chain.invoke({
                "context": context,
                "question": question,
            })
            break  # Success!
        except Exception as e:
            last_error = e
            wait_time = 2 ** attempt  # Exponential backoff: 1s, 2s, 4s...
            logger.warning(f"LLM attempt {attempt+1} failed: {e}. Retrying in {wait_time}s...")
            time.sleep(wait_time)
            
    if answer is None:
        logger.error(f"All {max_retries} LLM attempts failed. Last error: {last_error}")
        answer = "I'm sorry, the AI provider is currently overloaded (Too Many Requests). Please wait a moment and try again."

    # Step 4: Extract source info for attribution
    sources = []
    for doc in retrieved_docs:
        sources.append({
            "source_file": doc.metadata.get("source_file", "Unknown"),
            "page_number": doc.metadata.get("page_number", "N/A"),
            "section": doc.metadata.get("section", "Unknown"),
            "chunk_id": doc.metadata.get("chunk_id", ""),
        })

    logger.info("Answer generated successfully.")
    return {
        "answer": answer,
        "sources": sources,
        "context_used": context,
    }
