"""
Tests for chunking modules.
"""

import pytest
from chunking.text_chunker import chunk_documents
from chunking.image_chunker import chunk_images
from PIL import Image


def test_chunk_documents():
    """Test text chunking with overlap."""
    docs = [
        {"content": "A" * 1000, "source": "doc.txt", "page": 1, "type": "text"}
    ]
    chunks = chunk_documents(docs)
    
    assert len(chunks) > 1
    assert all(c["type"] == "text" for c in chunks)
    assert all("chunk_id" in c for c in chunks)
    assert all(c["source"] == "doc.txt" for c in chunks)


def test_chunk_images_small():
    """Test that small images are not tiled."""
    img = Image.new("RGB", (100, 100), color="blue")
    docs = [{"content": img, "caption": "Test", "source": "test.png", "type": "image"}]
    
    chunks = chunk_images(docs)
    
    assert len(chunks) == 1
    assert chunks[0]["type"] == "image"
    assert chunks[0]["tile_coords"] == (0, 0, 100, 100)


def test_chunk_images_large():
    """Test that large images are tiled into grid."""
    img = Image.new("RGB", (500, 500), color="green")
    docs = [{"content": img, "caption": "Big", "source": "big.png", "type": "image"}]
    
    chunks = chunk_images(docs)
    
    # Should be tiled (500x500 with 224x224 tiles)
    assert len(chunks) > 1
    assert all(c["type"] == "image" for c in chunks)
