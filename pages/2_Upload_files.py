import logging
import os
import time
import streamlit as st
from PyPDF2 import PdfReader

from src.constants import OPENSEARCH_INDEX, TEXT_CHUNK_SIZE
from src.embeddings import generate_embeddings, get_embedding_model
from src.ingestion import (
    bulk_index_documents,
    create_index,
    delete_documents_by_document_name,
)
from src.opensearch import get_opensearch_client
from src.utils import chunk_text, setup_logging

# Setup logging
setup_logging()
logger = logging.getLogger(__name__)

# Page config
st.set_page_config(page_title="upload_terminal", layout="wide")

# Hacker CSS
st.markdown(
    """
    <style>
    html, body, [class*="css"] {
        background-color: black;
        color: #00ff00;
        font-family: monospace;
    }

    .stFileUploader, .stButton button {
        background-color: black;
        color: #00ff00;
        border: 1px solid #00ff00;
    }

    .stButton button:hover {
        background-color: #00ff00;
        color: black;
    }

    hr {
        border: 1px solid #00ff00;
    }
    </style>
    """,
    unsafe_allow_html=True
)

def render_upload_page():

    st.write(">> INITIALIZING DOCUMENT MODULE...")
    st.write(">> LOADING EMBEDDING MODEL...")

    if "embedding_models_loaded" not in st.session_state:
        get_embedding_model()
        st.session_state["embedding_models_loaded"] = True

    st.write(">> MODEL READY")

    # OpenSearch
    st.write(">> CONNECTING TO OPENSEARCH...")
    client = get_opensearch_client()
    create_index(client)
    st.write(">> INDEX READY")

    UPLOAD_DIR = "uploaded_files"
    os.makedirs(UPLOAD_DIR, exist_ok=True)

    # Load indexed documents
    st.session_state["documents"] = []

    query = {
        "size": 0,
        "aggs": {"unique_docs": {"terms": {"field": "document_name", "size": 10000}}},
    }

    response = client.search(index=OPENSEARCH_INDEX, body=query)
    document_names = [b["key"] for b in response["aggregations"]["unique_docs"]["buckets"]]

    for name in document_names:
        file_path = os.path.join(UPLOAD_DIR, name)
        st.session_state["documents"].append(
            {"filename": name, "file_path": file_path}
        )

    st.write("---")
    st.write(">> UPLOAD FILES")

    uploaded_files = st.file_uploader(">> SELECT PDF", type="pdf", accept_multiple_files=True)

    if uploaded_files:
        for file in uploaded_files:
            if file.name in document_names:
                st.write(f">> WARNING: {file.name} EXISTS")
                continue

            st.write(f">> SAVING: {file.name}")

            path = os.path.join(UPLOAD_DIR, file.name)
            with open(path, "wb") as f:
                f.write(file.getbuffer())

            reader = PdfReader(path)
            text = "".join([p.extract_text() for p in reader.pages])

            st.write(">> CHUNKING...")
            chunks = chunk_text(text, chunk_size=TEXT_CHUNK_SIZE, overlap=100)

            st.write(">> GENERATING EMBEDDINGS...")
            embeddings = generate_embeddings(chunks)

            docs = [
                {
                    "doc_id": f"{file.name}_{i}",
                    "text": chunk,
                    "embedding": emb,
                    "document_name": file.name,
                }
                for i, (chunk, emb) in enumerate(zip(chunks, embeddings))
            ]

            st.write(">> INDEXING...")
            bulk_index_documents(docs)

            st.write(f">> SUCCESS: {file.name}")

        st.write(">> ALL FILES PROCESSED")

    # Document list
    if st.session_state["documents"]:
        st.write("---")
        st.write(">> INDEXED DOCUMENTS")

        for i, doc in enumerate(st.session_state["documents"], 1):
            col1, col2 = st.columns([4, 1])

            with col1:
                st.write(f">> [{i}] {doc['filename']}")

            with col2:
                if st.button("DEL", key=f"del_{i}"):

                    if os.path.exists(doc["file_path"]):
                        os.remove(doc["file_path"])

                    delete_documents_by_document_name(doc["filename"])

                    st.write(f">> DELETED: {doc['filename']}")
                    time.sleep(0.3)
                    st.rerun()


if __name__ == "__main__":
    if "documents" not in st.session_state:
        st.session_state["documents"] = []

    render_upload_page()