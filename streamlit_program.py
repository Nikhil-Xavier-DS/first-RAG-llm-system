import logging
import streamlit as st
import time

from src.utils import setup_logging

setup_logging()
logger = logging.getLogger(__name__)

# Page config
st.set_page_config(page_title="terminal", layout="wide")

# Hacker CSS (tight terminal look)
st.markdown(
    """
    <style>
    html, body, [class*="css"] {
        background-color: black;
        color: #00ff00;
        font-family: monospace;
    }

    .stTextInput input {
        background-color: black;
        color: #00ff00;
        border: none;
        border-bottom: 1px solid #00ff00;
    }

    .stTextInput input:focus {
        box-shadow: none;
        outline: none;
    }

    hr {
        border: 1px solid #00ff00;
    }
    </style>
    """,
    unsafe_allow_html=True
)


# Boot sequence (only runs once)
def boot_sequence():
    if "booted" not in st.session_state:
        lines = [
            ">> INITIALIZING SYSTEM CORE...",
            ">> LOADING AI MODULES...",
            ">> CONNECTING VECTOR DATABASE...",
            ">> MOUNTING OPENSEARCH INDEX...",
            ">> STARTING RAG ENGINE...",
            ">> SYSTEM ONLINE",
        ]

        placeholder = st.empty()

        for line in lines:
            placeholder.write(line)
            time.sleep(0.25)

        st.session_state.booted = True
        st.write("---")


# Terminal UI
def terminal_screen():

    boot_sequence()
    st.write(">> DOCUMENT ASSISTANT v1.0")



# run
if __name__ == "__main__":
    terminal_screen()