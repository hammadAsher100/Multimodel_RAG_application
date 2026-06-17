"""
Split images into tile sub-regions for embedding.
Each tile becomes an independent chunk.
For small images, the whole image is treated as one chunk.
"""

import uuid
from PIL import Image
from config.settings import IMAGE_TILE_SIZE, MIN_IMAGE_SIZE_FOR_TILING
from utils.logger import get_logger

logger = get_logger(__name__)


def chunk_images(image_docs: list[dict]) -> list[dict]:
    """
    Tile each image into fixed-size sub-images.
    Images smaller than MIN_IMAGE_SIZE_FOR_TILING are not tiled.
    
    Output chunk keys:
        chunk_id, source, type, image (PIL), caption, tile_coords (x1,y1,x2,y2)
    """
    chunks = []
    tw, th = IMAGE_TILE_SIZE
    min_w, min_h = MIN_IMAGE_SIZE_FOR_TILING
    
    for doc in image_docs:
        img: Image.Image = doc["content"]
        w, h = img.size
        
        if w < min_w or h < min_h:
            # Small image: treat as single chunk
            chunks.append({
                "chunk_id": str(uuid.uuid4()),
                "source": doc["source"],
                "type": "image",
                "image": img,
                "caption": doc.get("caption", ""),
                "tile_coords": (0, 0, w, h),
            })
        else:
            # Tile into grid
            for y in range(0, h, th):
                for x in range(0, w, tw):
                    x2, y2 = min(x + tw, w), min(y + th, h)
                    tile = img.crop((x, y, x2, y2))
                    chunks.append({
                        "chunk_id": str(uuid.uuid4()),
                        "source": doc["source"],
                        "type": "image",
                        "image": tile,
                        "caption": f"{doc.get('caption', '')} [tile ({x},{y})-({x2},{y2})]",
                        "tile_coords": (x, y, x2, y2),
                    })
    
    logger.info(f"Image chunking: {len(image_docs)} images → {len(chunks)} tiles")
    return chunks
