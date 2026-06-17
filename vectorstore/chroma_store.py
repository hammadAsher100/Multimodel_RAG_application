"""
ChromaDB wrapper for storing and querying text and image embeddings.

Two separate collections are maintained:
  - text_chunks:  for text document embeddings
  - image_chunks: for image tile embeddings

ChromaDB persists automatically to disk at CHROMA_PERSIST_DIR.
"""

import numpy as np
import chromadb
from chromadb.config import Settings
from vectorstore.schema import ChunkMetadata
from config.settings import (
    CHROMA_PERSIST_DIR,
    TEXT_COLLECTION,
    IMAGE_COLLECTION,
    DISTANCE_METRIC,
    TOP_K,
)
from utils.logger import get_logger

logger = get_logger(__name__)

# ChromaDB distance metric mapping
_METRIC_MAP = {"cosine": "cosine", "l2": "l2", "ip": "ip"}


class ChromaStore:
    """
    Manages two ChromaDB collections: one for text, one for images.
    Initializes a persistent client on construction.
    """
    
    def __init__(self):
        self._client = chromadb.PersistentClient(
            path=CHROMA_PERSIST_DIR,
            settings=Settings(anonymized_telemetry=False),
        )
        metric = _METRIC_MAP.get(DISTANCE_METRIC, "cosine")
        
        self._text_col = self._client.get_or_create_collection(
            name=TEXT_COLLECTION,
            metadata={"hnsw:space": metric},
        )
        self._image_col = self._client.get_or_create_collection(
            name=IMAGE_COLLECTION,
            metadata={"hnsw:space": metric},
        )
        logger.info(
            f"ChromaDB ready — text: {self._text_col.count()} docs, "
            f"image: {self._image_col.count()} docs"
        )

    # ------------------------------------------------------------------ #
    #  Upsert                                                              #
    # ------------------------------------------------------------------ #
    
    def add_text_chunks(self, chunks: list[dict]) -> None:
        """
        Insert or update text chunks into the text collection.
        Each chunk dict must have: chunk_id, text, embedding, source, page
        """
        if not chunks:
            return
        
        ids = [c["chunk_id"] for c in chunks]
        embeddings = [c["embedding"].tolist() for c in chunks]
        documents = [c["text"] for c in chunks]
        metadatas = [
            ChunkMetadata(
                chunk_id=c["chunk_id"],
                source=c["source"],
                chunk_type="text",
                text=c["text"],
                page=c.get("page", 0),
            ).to_dict()
            for c in chunks
        ]
        
        self._text_col.upsert(
            ids=ids,
            embeddings=embeddings,
            documents=documents,
            metadatas=metadatas,
        )
        logger.info(f"Upserted {len(chunks)} text chunks into ChromaDB")
    
    def add_image_chunks(self, chunks: list[dict]) -> None:
        """
        Insert or update image chunks into the image collection.
        Each chunk dict must have: chunk_id, caption, embedding, source, tile_coords
        """
        if not chunks:
            return
        
        ids = [c["chunk_id"] for c in chunks]
        embeddings = [c["embedding"].tolist() for c in chunks]
        documents = [c.get("caption", "") for c in chunks]
        metadatas = [
            ChunkMetadata(
                chunk_id=c["chunk_id"],
                source=c["source"],
                chunk_type="image",
                caption=c.get("caption", ""),
                tile_coords=c.get("tile_coords"),
            ).to_dict()
            for c in chunks
        ]
        
        self._image_col.upsert(
            ids=ids,
            embeddings=embeddings,
            documents=documents,
            metadatas=metadatas,
        )
        logger.info(f"Upserted {len(chunks)} image chunks into ChromaDB")

    # ------------------------------------------------------------------ #
    #  Query                                                               #
    # ------------------------------------------------------------------ #
    
    def query_text(
        self,
        query_embedding: np.ndarray,
        top_k: int = TOP_K,
        where: dict | None = None,
    ) -> list[ChunkMetadata]:
        """Semantic search over the text collection."""
        results = self._text_col.query(
            query_embeddings=[query_embedding.tolist()],
            n_results=min(top_k, self._text_col.count() or 1),
            where=where,
            include=["metadatas", "distances"],
        )
        return self._parse_results(results)
    
    def query_images(
        self,
        query_embedding: np.ndarray,
        top_k: int = TOP_K,
        where: dict | None = None,
    ) -> list[ChunkMetadata]:
        """Semantic search over the image collection."""
        if self._image_col.count() == 0:
            return []
        results = self._image_col.query(
            query_embeddings=[query_embedding.tolist()],
            n_results=min(top_k, self._image_col.count()),
            where=where,
            include=["metadatas", "distances"],
        )
        return self._parse_results(results)
    
    # ------------------------------------------------------------------ #
    #  Utilities                                                           #
    # ------------------------------------------------------------------ #
    
    def _parse_results(self, results: dict) -> list[ChunkMetadata]:
        chunks = []
        metadatas = results.get("metadatas", [[]])[0]
        distances = results.get("distances", [[]])[0]
        for meta, dist in zip(metadatas, distances):
            score = 1.0 - dist if DISTANCE_METRIC == "cosine" else -dist
            chunks.append(ChunkMetadata.from_chroma_result(meta, score=score))
        return chunks
    
    def reset_collections(self) -> None:
        """Delete and recreate both collections. Use with caution."""
        self._client.delete_collection(TEXT_COLLECTION)
        self._client.delete_collection(IMAGE_COLLECTION)
        logger.warning("ChromaDB collections reset")
        self.__init__()
    
    def stats(self) -> dict:
        return {
            "text_chunks": self._text_col.count(),
            "image_chunks": self._image_col.count(),
        }
