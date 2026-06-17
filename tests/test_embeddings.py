"""
Tests for embedding modules.
"""

import pytest
import numpy as np
from embeddings.text_embedder import embed_texts
from embeddings.image_embedder import embed_images
from embeddings.embedder_factory import batch_embed_chunks
from PIL import Image


def test_embed_texts():
    """Test text embedding generation."""
    texts = ["Hello world", "This is a test"]
    embeddings = embed_texts(texts)
    
    assert embeddings.shape[0] == 2
    assert embeddings.dtype == np.float32
    # Check L2 normalization
    norms = np.linalg.norm(embeddings, axis=1)
    assert np.allclose(norms, 1.0, atol=1e-5)


def test_embed_images():
    """Test image embedding generation."""
    img1 = Image.new("RGB", (224, 224), color="red")
    img2 = Image.new("RGB", (224, 224), color="blue")
    
    embeddings = embed_images([img1, img2])
    
    assert embeddings.shape[0] == 2
    assert embeddings.dtype == np.float32
    # Check L2 normalization
    norms = np.linalg.norm(embeddings, axis=1)
    assert np.allclose(norms, 1.0, atol=1e-5)


def test_batch_embed_chunks():
    """Test batch embedding of mixed chunks."""
    img = Image.new("RGB", (100, 100), color="yellow")
    chunks = [
        {"type": "text", "text": "Sample text", "chunk_id": "1"},
        {"type": "image", "image": img, "chunk_id": "2"}
    ]
    
    result = batch_embed_chunks(chunks)
    
    assert len(result) == 2
    assert "embedding" in result[0]
    assert "embedding" in result[1]
    assert isinstance(result[0]["embedding"], np.ndarray)
