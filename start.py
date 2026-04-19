import os
import subprocess

from sentence_transformers import SentenceTransformer

MODEL_NAME = "sentence-transformers/all-mpnet-base-v2"
LOCAL_DIR = "embedding_model"

# Download model
def is_valid_model_dir(path):
    return os.path.exists(os.path.join(path, "config.json"))

if not is_valid_model_dir(LOCAL_DIR):
    print("Downloading model...")
    model = SentenceTransformer(MODEL_NAME)
    model.save(LOCAL_DIR)
else:
    print("Model already downloaded")

print("Model ready!")

subprocess.run(["streamlit", "run", "streamlit_program.py"]) 