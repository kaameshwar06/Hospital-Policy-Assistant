"""
Hospital Policy Assistant — Streamlit UI

A simple, functional chat interface for querying the RAG system.
Requires the FastAPI backend to be running.
"""

import streamlit as st
import requests
import json
import time

# --- Configuration ---
st.set_page_config(
    page_title="Hospital Policy Assistant",
    page_icon="🏥",
    layout="centered"
)

# API Endpoint
API_URL = "http://localhost:8000/api/v1"

# --- Session State ---
if "messages" not in st.session_state:
    st.session_state.messages = []

# --- Helper Functions ---
def check_backend_health():
    """Check if the FastAPI backend is running."""
    try:
        response = requests.get(f"{API_URL}/health", timeout=2)
        return response.status_code == 200, response.json()
    except requests.exceptions.RequestException:
        return False, None

def trigger_ingestion():
    """Trigger the /ingest endpoint."""
    with st.spinner("Ingesting documents... This may take a minute."):
        try:
            response = requests.post(f"{API_URL}/ingest", timeout=300)
            if response.status_code == 200:
                data = response.json()
                st.sidebar.success(f"✅ {data['message']}")
                st.rerun()
            else:
                st.sidebar.error(f"❌ Ingestion failed: {response.text}")
        except requests.exceptions.RequestException as e:
            st.sidebar.error(f"❌ Error communicating with API: {e}")

# --- Sidebar (Admin & Stats) ---
with st.sidebar:
    st.title("⚙️ System Status")
    
    is_healthy, health_data = check_backend_health()
    
    if is_healthy:
        st.success("Backend is Online")
        
        # Show DB Stats
        stats = health_data.get("db_stats", {})
        st.subheader("Knowledge Base Stats")
        st.metric("Total Chunks", stats.get("total_chunks", 0))
        st.caption(f"Collection: {stats.get('collection_name', 'unknown')}")
        
        st.divider()
        st.subheader("Data Management")
        st.markdown("Place PDFs in `./data/pdfs/` before clicking ingest.")
        if st.button("📥 Run Ingestion Pipeline", use_container_width=True):
            trigger_ingestion()
            
    else:
        st.error("Backend is Offline")
        st.markdown("Please start the FastAPI server:")
        st.code("uvicorn api.main:app --reload")

# --- Main Chat Interface ---
st.title("🏥 Hospital Policy Assistant")
st.markdown("Ask me questions about hospital policies, procedures, and guidelines. My answers are strictly grounded in the provided documents.")

# Display chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        
        # Display sources if available (for assistant messages)
        if "sources" in message and message["sources"]:
            with st.expander("📚 View Sources"):
                for idx, source in enumerate(message["sources"], 1):
                    st.markdown(f"**[{idx}] {source['source_file']}** (Page {source['page_number']})")
                    st.caption(f"Section: {source['section']}")

# Chat input handler
if prompt := st.chat_input("E.g., What is the emergency leave policy?"):
    
    if not is_healthy:
        st.error("Cannot send message. Backend API is offline.")
        st.stop()
        
    # Add user message to state and display
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Call API and display assistant response
    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        message_placeholder.markdown("*(Thinking...)*")
        
        try:
            start_time = time.time()
            response = requests.post(
                f"{API_URL}/query",
                json={"question": prompt},
                timeout=60
            )
            
            if response.status_code == 200:
                data = response.json()
                answer = data["answer"]
                sources = data["sources"]
                
                # Update placeholder with final answer
                message_placeholder.markdown(answer)
                
                # Show sources immediately in UI
                if sources:
                    with st.expander("📚 View Sources", expanded=False):
                        for idx, source in enumerate(sources, 1):
                            st.markdown(f"**[{idx}] {source['source_file']}** (Page {source['page_number']})")
                            st.caption(f"Section: {source['section']}")
                            
                st.caption(f"⏱️ Response time: {time.time() - start_time:.2f}s")
                
                # Save to session state
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer,
                    "sources": sources
                })
                
            else:
                st.error(f"API Error ({response.status_code}): {response.text}")
                
        except requests.exceptions.RequestException as e:
            st.error(f"Failed to connect to API: {e}")
