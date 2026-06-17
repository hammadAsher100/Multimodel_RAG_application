"""
Generate L2-normalized text embeddings using SentenceTransformers.
Uses singleton pattern — model loads once per process.
"""

import numpy as np
from sentence_transformers import SentenceTransformer
from config.settings import TEXT_MODEL
from utils.logger import get_logger

logger = get_logger(__name__)

_model: SentenceTransformer | None = None


def _get_model() -> SentenceTransformer:
    global _model
    if _model is None:
        logger.info(f"Loading text embedding model: {TEXT_MODEL}")
        _model = SentenceTransformer(TEXT_MODEL)
    return _model


def embed_texts(texts: list[str]) -> np.ndarray:
    """
    Embed a list of strings.
    Returns: float32 array of shape (N, embedding_dim), L2-normalized.
    """
    if not texts:
        return np.empty((0,), dtype=np.float32)
    model = _get_model()
    embeddings = model.encode(texts, convert_to_numpy=True, normalize_embeddings=True, show_progress_bar=False)
    return embeddings.astype(np.float32)
