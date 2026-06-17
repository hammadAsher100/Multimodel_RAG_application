"""
Tests for document ingestion modules.
"""

import pytest
from pathlib import Path
from ingestion.text_loader import load_text_file
from ingestion.image_loader import load_image_file
from ingestion.data_pipeline import ingest_files


def test_load_txt_file(tmp_path: Path):
    """Test loading a simple text file."""
    txt_file = tmp_path / "test.txt"
    txt_file.write_text("This is a test document.")
    
    docs = load_text_file(txt_file)
    assert len(docs) == 1
    assert docs[0]["content"] == "This is a test document."
    assert docs[0]["type"] == "text"
    assert docs[0]["source"] == "test.txt"


def test_unsupported_file_type():
    """Test that unsupported file types raise ValueError."""
    with pytest.raises(ValueError, match="Unsupported text format"):
        load_text_file("test.xyz")


def test_ingest_files_mixed(tmp_path: Path):
    """Test ingesting a mix of text and image files."""
    txt_file = tmp_path / "doc.txt"
    txt_file.write_text("Sample text")
    
    # Create a minimal 1x1 PNG
    from PIL import Image
    img = Image.new("RGB", (10, 10), color="red")
    img_file = tmp_path / "image.png"
    img.save(img_file)
    
    text_docs, image_docs = ingest_files([txt_file, img_file])
    
    assert len(text_docs) == 1
    assert len(image_docs) == 1
    assert text_docs[0]["type"] == "text"
    assert image_docs[0]["type"] == "image"
