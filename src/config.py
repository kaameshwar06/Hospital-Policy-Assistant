"""
Hospital Policy Assistant — Centralized Configuration

Uses pydantic-settings to load and validate environment variables
from .env file. Single source of truth for all configuration.
"""

from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",  # Ignore extra env vars not defined here
    )

    # --- LLM Provider ---
    llm_provider: str = "openrouter"  # "openrouter" or "ollama"

    # --- OpenRouter ---
    openrouter_api_key: str = ""
    openrouter_model: str = "google/gemini-2.0-flash"

    # --- Ollama ---
    ollama_model: str = "llama3.1"
    ollama_base_url: str = "http://localhost:11434"

    # --- Embedding Model ---
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"

    # --- Chroma ---
    chroma_persist_dir: str = "./chroma_db"
    chroma_collection: str = "hospital_policies"

    # --- Chunking ---
    chunk_size: int = 700
    chunk_overlap: int = 100

    # --- Retrieval ---
    retrieval_k: int = 3

    # --- API ---
    api_host: str = "0.0.0.0"
    api_port: int = 8000

    # --- Data ---
    pdf_directory: str = "./data/pdfs"

    @property
    def chroma_persist_path(self) -> Path:
        """Return absolute path for Chroma persistence directory."""
        return Path(self.chroma_persist_dir).resolve()

    @property
    def pdf_directory_path(self) -> Path:
        """Return absolute path for PDF input directory."""
        return Path(self.pdf_directory).resolve()


# Singleton settings instance — import this wherever config is needed
settings = Settings()
