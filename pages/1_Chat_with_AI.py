import logging
import os
import streamlit as st

from src.chat import (
    ensure_model_pulled,
    generate_response_streaming,
    get_embedding_model,
)
from src.ingestion import create_index, get_opensearch_client
from src.constants import OLLAMA_MODEL_NAME, OPENSEARCH_INDEX
from src.utils import setup_logging

# Setup logging
setup_logging()
logger = logging.getLogger(__name__)

# Page config
st.set_page_config(page_title="terminal", layout="wide")

# Hacker CSS
st.markdown(
    """
    <style>
    html, body, [class*="css"] {
        background-color: black;
        color: #00ff00;
        font-family: monospace;
    }

    .stTextInput input, .stChatInput input {
        background-color: black;
        color: #00ff00;
        border: 1px solid #00ff00;
    }

    .stSidebar {
        background-color: black;
        color: #00ff00;
    }

    hr {
        border: 1px solid #00ff00;
    }
    </style>
    """,
    unsafe_allow_html=True
)

# Main app
def render_chatbot_page():
    st.write(">> INITIALIZING SYSTEM...")
    st.write(">> CONNECTING TO OPENSEARCH...")

    # Session defaults
    if "use_hybrid_search" not in st.session_state:
        st.session_state["use_hybrid_search"] = True
    if "num_results" not in st.session_state:
        st.session_state["num_results"] = 5
    if "temperature" not in st.session_state:
        st.session_state["temperature"] = 0.7

    # Connect to OpenSearch
    client = get_opensearch_client()
    create_index(client)

    st.write(">> OPENSEARCH READY")

    # Sidebar (system panel)
    st.sidebar.write(">> SYSTEM CONFIG")

    st.session_state["use_hybrid_search"] = st.sidebar.checkbox(
        "[RAG MODE]", value=st.session_state["use_hybrid_search"]
    )

    st.session_state["num_results"] = st.sidebar.number_input(
        "[CONTEXT SIZE]",
        min_value=1,
        max_value=10,
        value=st.session_state["num_results"],
    )

    st.session_state["temperature"] = st.sidebar.slider(
        "[TEMPERATURE]",
        0.0, 1.0, st.session_state["temperature"]
    )

    st.sidebar.write("---")
    st.sidebar.write(">> MODEL:", OLLAMA_MODEL_NAME)

    # Load models once
    if "models_loaded" not in st.session_state:
        st.write(">> LOADING MODELS...")
        get_embedding_model()
        ensure_model_pulled(OLLAMA_MODEL_NAME)
        st.session_state["models_loaded"] = True
        st.write(">> MODELS READY")

    # Chat history
    if "chat_history" not in st.session_state:
        st.session_state["chat_history"] = []

    # Display chat as terminal log
    for msg in st.session_state["chat_history"]:
        role = "USER" if msg["role"] == "user" else "AI"
        st.write(f">> {role}: {msg['content']}")

    # Input
    prompt = st.chat_input(">>")

    if prompt:
        st.write(f">> USER: {prompt}")
        st.session_state["chat_history"].append(
            {"role": "user", "content": prompt}
        )

        response_text = ""
        response_placeholder = st.empty()

        with st.spinner(">> PROCESSING..."):
            stream = generate_response_streaming(
                prompt,
                use_hybrid_search=st.session_state["use_hybrid_search"],
                num_results=st.session_state["num_results"],
                temperature=st.session_state["temperature"],
                chat_history=st.session_state["chat_history"],
            )

        if stream:
            for chunk in stream:
                if (
                    isinstance(chunk, dict)
                    and "message" in chunk
                    and "content" in chunk["message"]
                ):
                    response_text += chunk["message"]["content"]
                    response_placeholder.write(f">> AI: {response_text}▌")

        response_placeholder.write(f">> AI: {response_text}")

        st.session_state["chat_history"].append(
            {"role": "assistant", "content": response_text}
        )


# Run
if __name__ == "__main__":
    render_chatbot_page()