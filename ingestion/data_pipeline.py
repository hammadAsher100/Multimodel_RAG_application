"""
Unified ingestion coordinator.
Accepts a list of file paths, detects their types, and routes to the appropriate loader.
Returns a unified list of raw document dicts.
"""

from pathlib import Path
from utils.file_utils import detect_file_type
from utils.logger import get_logger
from ingestion.text_loader import load_text_file
from ingestion.image_loader import load_image_file

logger = get_logger(__name__)


def ingest_files(file_paths: list[str | Path]) -> tuple[list[dict], list[dict]]:
    """
    Process a list of files.
    
    Returns:
        text_docs: list of text document dicts
        image_docs: list of image document dicts
    """
    text_docs, image_docs = [], []
    
    for fp in file_paths:
        try:
            file_type = detect_file_type(fp)
            if file_type == "text":
                docs = load_text_file(fp)
                text_docs.extend(docs)
                logger.info(f"Ingested {len(docs)} text sections from {Path(fp).name}")
            elif file_type == "image":
                imgs = load_image_file(fp)
                image_docs.extend(imgs)
                logger.info(f"Ingested {len(imgs)} image(s) from {Path(fp).name}")
        except Exception as e:
            logger.error(f"Skipping {fp}: {e}")
    
    logger.info(f"Total: {len(text_docs)} text docs, {len(image_docs)} image docs")
    return text_docs, image_docs
