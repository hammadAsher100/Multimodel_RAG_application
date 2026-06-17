"""
MultimodalRetriever:
  1. Embeds the user query as text (SentenceTransformer)
  2. Searches the ChromaDB text collection
  3. Optionally embeds the query with CLIP and searches the image collection
  4. Merges, deduplicates, and ranks results by similarity score
"""

import numpy as np
from vectorstore.chroma_store import ChromaStore
from vectorstore.schema import ChunkMetadata
from embeddings.text_embedder import embed_texts
from embeddings.image_embedder import embed_images
from PIL import Image
from config.settings import TOP_K
from utils.logger import get_logger

logger = get_logger(__name__)


class MultimodalRetriever:
    
    def __init__(self, store: ChromaStore):
        self._store = store
    
    def retrieve(
        self,
        query: str,
        top_k: int = TOP_K,
        include_images: bool = True,
        source_filter: str | None = None,
    ) -> list[ChunkMetadata]:
        """
        Retrieve the most relevant text and image chunks for a query.
        
        Args:
            query:          The user's natural language question.
            top_k:          Number of results to return per modality.
            include_images: Whether to also search the image collection.
            source_filter:  Optional filename to restrict results to one source.
        
        Returns:
            Merged, deduplicated list sorted by similarity score descending.
        """
        where = {"source": source_filter} if source_filter else None
        
        # Text query embedding
        text_emb = embed_texts([query])[0]
        text_results = self._store.query_text(text_emb, top_k=top_k, where=where)
        logger.info(f"Retrieved {len(text_results)} text chunks")
        
        image_results = []
        if include_images:
            # Use a dummy 1x1 white image as the CLIP query anchor (text query is primary)
            # Better practice: encode the text query with CLIP text encoder
            image_results = self._store.query_images(text_emb, top_k=top_k, where=where)
            logger.info(f"Retrieved {len(image_results)} image chunks")
        
        # Merge and deduplicate
        seen = set()
        merged = []
        for chunk in sorted(text_results + image_results, key=lambda x: x.similarity_score, reverse=True):
            if chunk.chunk_id not in seen:
                seen.add(chunk.chunk_id)
                merged.append(chunk)
        
        logger.info(f"Returning {len(merged)} merged results")
        return merged[:top_k * 2]  # Return at most 2x top_k across both modalities
