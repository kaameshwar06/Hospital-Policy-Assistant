"""
Hospital Policy Assistant — LLM Provider Factory

Supports two LLM backends:
  - OpenRouter (cloud): via langchain-openrouter
  - Ollama (local): via langchain-ollama

Selected by LLM_PROVIDER environment variable.
"""

import logging
from langchain_core.language_models import BaseChatModel
from src.config import settings

logger = logging.getLogger(__name__)


def get_llm() -> BaseChatModel:
    """
    Create and return the configured LLM instance.

    Returns:
        Configured chat model instance.
    """
    provider = settings.llm_provider.lower()

    if provider == "openrouter":
        logger.info(f"Initializing OpenRouter LLM: {settings.openrouter_model}")
        if not settings.openrouter_api_key or settings.openrouter_api_key == "your-openrouter-api-key-here":
            raise ValueError(
                "OPENROUTER_API_KEY not set. Get your key from https://openrouter.ai/keys"
            )
        from langchain_openrouter import ChatOpenRouter
        return ChatOpenRouter(
            model=settings.openrouter_model,
            openrouter_api_key=settings.openrouter_api_key,
            temperature=0.1,
            max_tokens=1024,
        )

    elif provider == "ollama":
        logger.info(f"Initializing Ollama LLM: {settings.ollama_model}")
        from langchain_ollama import ChatOllama
        return ChatOllama(
            model=settings.ollama_model,
            base_url=settings.ollama_base_url,
            temperature=0.1,
        )

    else:
        raise ValueError(f"Unsupported LLM provider: '{provider}'. Use 'openrouter' or 'ollama'.")
