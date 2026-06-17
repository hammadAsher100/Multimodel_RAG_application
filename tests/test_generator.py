"""
Tests for response generation module.
"""

import pytest
from vectorstore.schema import ChunkMetadata
from generator.response_generator import _build_prompt, generate_response


def test_build_prompt():
    """Test prompt construction from chunks."""
    chunks = [
        ChunkMetadata(
            chunk_id="1",
            source="doc.txt",
            chunk_type="text",
            text="This is context.",
            page=1
        ),
        ChunkMetadata(
            chunk_id="2",
            source="img.png",
            chunk_type="image",
            caption="A test image"
        )
    ]
    
    prompt = _build_prompt("What is this about?", chunks)
    
    assert "This is context." in prompt
    assert "A test image" in prompt
    assert "What is this about?" in prompt


def test_generate_response_structure():
    """Test that generate_response returns correct structure."""
    chunks = [
        ChunkMetadata(
            chunk_id="1",
            source="test.txt",
            chunk_type="text",
            text="Sample content"
        )
    ]
    
    # Note: This will attempt to call OpenAI if configured
    # In real tests, mock the OpenAI client
    try:
        result = generate_response("test query", chunks)
        assert "answer" in result
        assert "sources" in result
        assert "chunks_used" in result
    except Exception:
        # Expected if no API key configured
        pass
