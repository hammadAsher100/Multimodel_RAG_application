"""
Add embeddings to chunks in place.
Routes to TextEmbedder or ImageEmbedder based on chunk type.
Processes in batches for memory efficiency.
"""

import numpy as np
from embeddings.text_embedder import embed_texts
from embeddings.image_embedder import embed_images
from utils.logger import get_logger

logger = get_logger(__name__)
BATCH_SIZE = 32


def batch_embed_chunks(chunks: list[dict]) -> list[dict]:
    """
    Adds 'embedding' key (np.ndarray) to each chunk dict in place.
    Separates text and image chunks, embeds in batches, then re-merges.
    Returns the original list with embeddings added.
    """
    text_chunks = [(i, c) for i, c in enumerate(chunks) if c["type"] == "text"]
    image_chunks = [(i, c) for i, c in enumerate(chunks) if c["type"] == "image"]
    
    # Embed text chunks
    for start in range(0, len(text_chunks), BATCH_SIZE):
        batch = text_chunks[start:start + BATCH_SIZE]
        texts = [c["text"] for _, c in batch]
        embs = embed_texts(texts)
        for (idx, chunk), emb in zip(batch, embs):
            chunks[idx]["embedding"] = emb
    
    # Embed image chunks
    for start in range(0, len(image_chunks), BATCH_SIZE):
        batch = image_chunks[start:start + BATCH_SIZE]
        images = [c["image"] for _, c in batch]
        embs = embed_images(images)
        for (idx, chunk), emb in zip(batch, embs):
            chunks[idx]["embedding"] = emb
    
    logger.info(f"Embedded {len(text_chunks)} text + {len(image_chunks)} image chunks")
    return chunks
