# 🧠 PROJECT CONTEXT — Hospital Policy Assistant (Week 1)

## 📌 Project Overview

This project is an AI-powered Hospital Policy Assistant built using a Retrieval-Augmented Generation (RAG) architecture.

The system enables users (hospital staff, doctors, patients) to query hospital policy documents and receive accurate, context-aware answers grounded strictly in the uploaded documents.

---

## 🎯 Week 1 Objective

Build the **Knowledge Base Layer** and a **Basic Chat Interface**.

This includes:

1. Document ingestion (PDF parsing)
2. Intelligent chunking
3. Embedding generation
4. Vector storage using Chroma
5. Retrieval pipeline
6. Basic question-answer flow

---

## 🏗️ System Architecture (Week 1 Scope)

User Query
→ Retrieve relevant document chunks
→ Send context + query to LLM
→ Generate answer
→ Return response

---

## 📂 Data Pipeline

### Step 1: Document Loading

* Input format: PDF
* Loader: PyPDFLoader (LangChain)
* Extract:

  * Text
  * Page numbers
  * Document name

---

### Step 2: Chunking Strategy (CRITICAL COMPONENT)

We use RecursiveCharacterTextSplitter with:

* chunk_size: 700
* chunk_overlap: 100

### Rationale:

* Balances precision and context
* Prevents context fragmentation
* Aligns with modern RAG best practices (400–1000 tokens)

### Rules:

* Never split mid-sentence if possible
* Preserve semantic structure (paragraphs, sections)
* Maintain logical completeness of chunks

---

### Step 3: Metadata Enrichment

Each chunk MUST include:

* source_file: filename
* page_number: original page
* chunk_id: unique identifier
* section (if detectable)

### Purpose:

* Enables traceability
* Supports source attribution
* Improves retrieval filtering

---

### Step 4: Embedding Model

Use:

* sentence-transformers/all-MiniLM-L6-v2

### Reason:

* Lightweight
* Fast
* Free
* Good semantic similarity performance

---

### Step 5: Vector Database

Use Chroma with persistent storage.

Configuration:

* persist_directory: ./chroma_db
* Collection name: hospital_policies

### Requirements:

* Store embeddings + metadata
* Enable similarity search
* Persist across sessions

---

### Step 6: Retrieval Strategy

* Top-K retrieval: k = 3
* Similarity-based search

### Future scope (not in Week 1):

* Hybrid retrieval (BM25 + vector)
* Re-ranking

---

### Step 7: LLM Integration

Options:

* OpenRouter (cloud)
* Ollama (local)

### Week 1 requirement:

* Basic Q&A pipeline (no optimization yet)

---

### Step 8: Basic Chat Interface

Frontend:

* Streamlit

Features:

* Input box
* Display response
* Minimal UI (functionality > design)

---

## 🧪 Testing Plan (Week 1)

### Functional Testing

1. Document ingestion works correctly
2. Chunking produces meaningful segments
3. Embeddings are generated without errors
4. Chroma stores and retrieves correctly

---

### QA Testing

Test queries:

* "What is the leave policy?"
* "Explain emergency procedures"
* "What are staff responsibilities?"

Expected:

* Answer must come from document context
* No hallucinated information

---

### Edge Cases

* Empty query
* Irrelevant query
* No matching chunks

System must:
→ Return "No relevant information found"

---

## ⚠️ Constraints & Rules

* DO NOT hallucinate answers
* ONLY answer from retrieved context
* If context insufficient → say "I don’t know"

---

## 🚀 Success Criteria (Week 1)

✔ Documents successfully parsed
✔ Chunks correctly generated
✔ Embeddings stored in Chroma
✔ Retrieval returns relevant chunks
✔ Basic Q&A works

---

## 🔥 Key Insight

Retrieval quality determines system accuracy more than the LLM itself.

Focus:

* Chunk quality
* Metadata
* Retrieval tuning

---

## 📌 Deliverable (End of Week 1)

A working system that:

* Accepts PDFs
* Stores knowledge in Chroma
* Answers questions using retrieved context
