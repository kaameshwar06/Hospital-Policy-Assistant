# 🏥 Hospital Policy Assistant (HPA)

An AI-powered Retrieval-Augmented Generation (RAG) system designed to answer questions strictly grounded in hospital policy documents. Built with LangChain, ChromaDB, FastAPI, and Streamlit.

---

## 🚀 Features

*   **PDF Ingestion:** Automatically loads and parses hospital policy PDFs.
*   **Intelligent Chunking:** Semantic chunking respecting paragraph and sentence boundaries.
*   **Vector Search:** Local embedding generation (`all-MiniLM-L6-v2`) and persistent storage using ChromaDB.
*   **Strict Grounding:** The LLM is heavily prompted to *only* answer using the retrieved context and prevent hallucination.
*   **Source Attribution:** Every answer provides clickable source citations (document name, page number, section).
*   **Dual LLM Support:** Easily switch between cloud APIs (e.g., OpenRouter) and local models (e.g., Ollama).

---

## 🛠️ Project Setup

### 1. Prerequisites
*   Python 3.10+
*   Git

### 2. Clone & Install
Open your terminal and run:
```bash
# Clone the repository (if applicable)
# git clone <your-repo-url>
# cd HPA

# Create and activate a virtual environment
python -m venv .venv
# On Windows:
.venv\Scripts\activate
# On Mac/Linux:
# source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Configuration
1. Copy the example environment file:
   ```bash
   # On Windows
   copy .env.example .env
   # On Mac/Linux
   cp .env.example .env
   ```
2. Open the `.env` file and configure your LLM settings.
   * By default, it is configured to use OpenRouter's free auto-router (`openrouter/free`).
   * **You must add your `OPENROUTER_API_KEY`** if using OpenRouter.

### 4. Add Documents
Before running the system, place your hospital policy PDF files inside the `data/pdfs/` directory.
*(Note: A script to generate a sample PDF is provided at `scripts/create_sample_pdf.py`)*

---

## ▶️ Running the System

The system consists of two parts: a FastAPI backend and a Streamlit frontend UI. You need to run both simultaneously in separate terminal windows.

### Terminal 1: Start the Backend API
Make sure your virtual environment is activated, then run:
```bash
uvicorn api.main:app --reload
```
*The API will be available at `http://localhost:8000`.*

### Terminal 2: Start the Frontend UI
Open a new terminal, activate the virtual environment again, and run:
```bash
streamlit run ui/app.py
```
*The UI will open in your browser automatically (usually at `http://localhost:8501`).*

---

## 💻 Using the Assistant

1. Once the Streamlit UI is open, look at the left sidebar.
2. Under **Data Management**, click the **"Run Ingestion Pipeline"** button. This will parse your PDFs, embed them, and save them to the Chroma database.
3. Once ingestion is complete, type a question in the chat box (e.g., *"What is the emergency leave policy?"*).
4. The assistant will provide an answer along with an expandable "View Sources" dropdown detailing exactly where it found the information.

---

## 🧪 Running Tests

To verify the system is working correctly, you can run the automated test suite:
```bash
pytest tests/ -v
```
*(This will use a temporary test database so it won't affect your actual data).*
