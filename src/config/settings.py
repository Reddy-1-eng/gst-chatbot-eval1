"""
Configuration settings for the Llama FAQ Chatbot
"""

import os
from pathlib import Path

# Base directory
BASE_DIR = Path(__file__).parent.parent.parent

# Model Configuration
MODEL_CONFIG = {
    # Ollama model name that is already installed locally (e.g., "llama3:latest")
    "ollama_model": "llama3:latest",
    "temperature": 0.4,
    "max_tokens": 512
}

# FAQ Database Configuration
FAQ_CONFIG = {
    "categories": ["general", "technical", "billing"],
    "max_faqs_per_category": 10,
    "similarity_threshold": 0.3
}

# RAG Configuration
RAG_CONFIG = {
    "embedding_model": "sentence-transformers/all-MiniLM-L6-v2",
    "chunk_size": 800,
    "chunk_overlap": 120,
    "top_k": 5,
}

# Streamlit Configuration
STREAMLIT_CONFIG = {
    "page_title": "FAQ Chatbot with Llama",
    "page_icon": "🤖",
    "layout": "wide"
}

# Logging Configuration
LOGGING_CONFIG = {
    "log_level": "INFO",
    "log_format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    "log_file": BASE_DIR / "logs" / "chatbot.log"
}

# Paths
PATHS = {
    "logs": BASE_DIR / "logs",
    "data": BASE_DIR / "src" / "data",
    "models": BASE_DIR / "src" / "models",
    "utils": BASE_DIR / "src" / "utils",
    "config": BASE_DIR / "src" / "config",
    "templates": BASE_DIR / "templates",
    "static": BASE_DIR / "static",
    "knowledge": BASE_DIR / "data" / "knowledge",
    "retrieval_index": BASE_DIR / "data" / "retrieval_index"
}

# Ensure directories exist
for path in PATHS.values():
    path.mkdir(parents=True, exist_ok=True)
