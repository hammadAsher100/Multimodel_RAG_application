"""
Shared data schema for chunk metadata.
"""

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class ChunkMetadata:
    chunk_id: str
    source: str
    chunk_type: str                      # "text" or "image"
    text: Optional[str] = None
    caption: Optional[str] = None
    page: Optional[int] = None
    tile_coords: Optional[tuple] = None
    similarity_score: float = 0.0
    
    def to_dict(self) -> dict:
        """Serialize to plain dict for ChromaDB metadata storage."""
        return {
            "chunk_id": self.chunk_id,
            "source": self.source,
            "chunk_type": self.chunk_type,
            "text": self.text or "",
            "caption": self.caption or "",
            "page": self.page or 0,
            "tile_coords": str(self.tile_coords) if self.tile_coords else "",
        }
    
    @classmethod
    def from_chroma_result(cls, meta: dict, score: float = 0.0) -> "ChunkMetadata":
        """Reconstruct from a ChromaDB query result metadata dict."""
        return cls(
            chunk_id=meta.get("chunk_id", ""),
            source=meta.get("source", ""),
            chunk_type=meta.get("chunk_type", ""),
            text=meta.get("text") or None,
            caption=meta.get("caption") or None,
            page=meta.get("page") or None,
            tile_coords=eval(meta["tile_coords"]) if meta.get("tile_coords") else None,
            similarity_score=score,
        )
