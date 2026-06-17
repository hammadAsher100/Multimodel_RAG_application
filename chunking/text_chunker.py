"""
Split text documents into overlapping chunks for embedding.
Preserves source metadata in every chunk.
"""

import uuid
from langchain_text_splitters import RecursiveCharacterTextSplitter
from config.settings import CHUNK_SIZE, CHUNK_OVERLAP
from utils.logger import get_logger

logger = get_logger(__name__)

_splitter = RecursiveCharacterTextSplitter(
    chunk_size=CHUNK_SIZE,
    chunk_overlap=CHUNK_OVERLAP,
    separators=["\n\n", "\n", ". ", " ", ""],
    length_function=len,
)


def chunk_documents(docs: list[dict]) -> list[dict]:
    """
    Split a list of text document dicts into smaller chunks.
    
    Input dict keys: content, source, page, type
    Output dict adds:  chunk_id, chunk_index, text (alias for content)
    """
    chunks = []
    for doc in docs:
        raw_chunks = _splitter.split_text(doc["content"])
        for i, text in enumerate(raw_chunks):
            if not text.strip():
                continue
            chunks.append({
                "chunk_id": str(uuid.uuid4()),
                "chunk_index": i,
                "text": text,
                "source": doc["source"],
                "page": doc.get("page", 0),
                "type": "text"
            })
    logger.info(f"Text chunking: {len(docs)} docs → {len(chunks)} chunks")
    return chunks
