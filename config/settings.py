"""
Load and expose all configuration values from config.yaml and .env.
All modules import from here — never read config files directly.
"""

import os
from pathlib import Path
import yaml
from dotenv import load_dotenv

load_dotenv()

_CONFIG_PATH = Path(__file__).parent / "config.yaml"

with open(_CONFIG_PATH, "r") as f:
    _cfg = yaml.safe_load(f)

# Chunking
CHUNK_SIZE: int = _cfg["chunking"]["text_chunk_size"]
CHUNK_OVERLAP: int = _cfg["chunking"]["text_chunk_overlap"]
IMAGE_TILE_SIZE: tuple = tuple(_cfg["chunking"]["image_tile_size"])
MIN_IMAGE_SIZE_FOR_TILING: tuple = tuple(_cfg["chunking"]["min_image_size_for_tiling"])

# Embeddings
TEXT_MODEL: str = _cfg["embeddings"]["text_model"]
IMAGE_MODEL: str = _cfg["embeddings"]["image_model"]
TEXT_EMBED_DIM: int = _cfg["embeddings"]["text_embedding_dim"]
IMAGE_EMBED_DIM: int = _cfg["embeddings"]["image_embedding_dim"]

# ChromaDB
CHROMA_PERSIST_DIR: str = _cfg["chromadb"]["persist_directory"]
TEXT_COLLECTION: str = _cfg["chromadb"]["text_collection_name"]
IMAGE_COLLECTION: str = _cfg["chromadb"]["image_collection_name"]
TOP_K: int = _cfg["chromadb"]["top_k"]
DISTANCE_METRIC: str = _cfg["chromadb"]["distance_metric"]

# LLM
LLM_PROVIDER: str = _cfg["llm"]["provider"]
LLM_MODEL: str = _cfg["llm"]["model_name"]
LLM_TEMPERATURE: float = _cfg["llm"]["temperature"]
LLM_MAX_TOKENS: int = _cfg["llm"]["max_tokens"]
LLM_SYSTEM_PROMPT: str = _cfg["llm"]["system_prompt"]

# API Keys (from .env only — never from config.yaml)
OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")
HUGGINGFACE_TOKEN: str = os.getenv("HUGGINGFACE_TOKEN", "")
