"""
Load text from PDF, TXT, and DOCX files.

Output format per document:
  {
    "content": str,
    "source": str,       # filename only
    "page": int,         # 1-indexed; 0 for non-paginated formats
    "type": "text"
  }
"""

from pathlib import Path
from typing import Generator
import fitz                    # PyMuPDF
import docx as python_docx
from utils.logger import get_logger

logger = get_logger(__name__)


def load_pdf(file_path: Path) -> Generator[dict, None, None]:
    """Yield one dict per page from a PDF file."""
    try:
        doc = fitz.open(str(file_path))
        for page_num, page in enumerate(doc, start=1):
            text = page.get_text("text").strip()
            if text:
                yield {
                    "content": text,
                    "source": file_path.name,
                    "page": page_num,
                    "type": "text"
                }
        logger.info(f"Loaded PDF: {file_path.name} ({doc.page_count} pages)")
    except Exception as e:
        logger.error(f"Failed to load PDF {file_path}: {e}")


def load_txt(file_path: Path) -> Generator[dict, None, None]:
    """Yield one dict for the full content of a TXT file."""
    try:
        content = file_path.read_text(encoding="utf-8", errors="replace").strip()
        if content:
            yield {"content": content, "source": file_path.name, "page": 0, "type": "text"}
        logger.info(f"Loaded TXT: {file_path.name}")
    except Exception as e:
        logger.error(f"Failed to load TXT {file_path}: {e}")


def load_docx(file_path: Path) -> Generator[dict, None, None]:
    """Yield one dict per paragraph from a DOCX file."""
    try:
        document = python_docx.Document(str(file_path))
        full_text = "\n".join(
            p.text.strip() for p in document.paragraphs if p.text.strip()
        )
        if full_text:
            yield {"content": full_text, "source": file_path.name, "page": 0, "type": "text"}
        logger.info(f"Loaded DOCX: {file_path.name}")
    except Exception as e:
        logger.error(f"Failed to load DOCX {file_path}: {e}")


def load_text_file(file_path: str | Path) -> list[dict]:
    """Route to the correct loader based on file extension."""
    path = Path(file_path)
    ext = path.suffix.lower()
    loaders = {".pdf": load_pdf, ".txt": load_txt, ".docx": load_docx}
    loader = loaders.get(ext)
    if loader is None:
        raise ValueError(f"Unsupported text format: {ext}")
    return list(loader(path))


if __name__ == "__main__":
    import sys
    docs = load_text_file(sys.argv[1])
    print(f"Loaded {len(docs)} document sections")
    print(docs[0])
