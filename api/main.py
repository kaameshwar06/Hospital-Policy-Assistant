"""
Hospital Policy Assistant — FastAPI Application

Main entry point for the REST API.
"""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.routes import router
from src.config import settings

# Configure basic logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan event handler for startup and shutdown.
    Pre-initializes the embedding model and vector store to avoid cold starts.
    """
    logger.info("Initializing HPA system components...")
    
    try:
        from src.embeddings import get_embedding_model
        from src.vector_store import get_vector_store
        
        # Force initialization and loading into memory
        get_embedding_model()
        get_vector_store()
        logger.info("Initialization complete.")
    except Exception as e:
        logger.error(f"Failed to initialize components during startup: {e}")
        
    yield
    
    logger.info("Shutting down HPA system...")

app = FastAPI(
    title="Hospital Policy Assistant API",
    description="RAG-powered API for answering hospital policy questions.",
    version="1.0.0",
    lifespan=lifespan
)

# Enable CORS for the Streamlit frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, restrict this to the UI host
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "api.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=True
    )
