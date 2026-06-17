"""
File type detection and safe path helpers.
"""

from pathlib import Path

SUPPORTED_TEXT_EXTENSIONS = {".pdf", ".txt", ".docx"}
SUPPORTED_IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp"}

def detect_file_type(file_path: str | Path) -> str:
    """
    Returns 'text', 'image', or raises ValueError for unsupported types.
    Does not rely on MIME type — extension is sufficient for this pipeline.
    """
    ext = Path(file_path).suffix.lower()
    if ext in SUPPORTED_TEXT_EXTENSIONS:
        return "text"
    if ext in SUPPORTED_IMAGE_EXTENSIONS:
        return "image"
    raise ValueError(f"Unsupported file type: {ext}")

def ensure_dir(path: str | Path) -> Path:
    """Create directory if it doesn't exist. Return resolved Path."""
    p = Path(path)
    p.mkdir(parents=True, exist_ok=True)
    return p
