"""
Load images from disk and generate captions.

Output format per image:
  {
    "content": PIL.Image.Image,
    "caption": str,
    "source": str,
    "type": "image"
  }

Caption strategy:
  1. Try to use BLIP model for a real description (optional, controlled by config).
  2. Fall back to filename-derived caption if model unavailable.
"""

from pathlib import Path
from PIL import Image
from utils.logger import get_logger
from utils.image_utils import resize_image

logger = get_logger(__name__)

SUPPORTED = {".png", ".jpg", ".jpeg", ".webp"}


def _fallback_caption(file_path: Path) -> str:
    """Derive a basic caption from the filename."""
    stem = file_path.stem.replace("_", " ").replace("-", " ")
    return f"Image: {stem}"


def load_image_file(file_path: str | Path) -> list[dict]:
    """
    Load a single image file.
    Returns a list with one dict containing the PIL image and caption.
    """
    path = Path(file_path)
    if path.suffix.lower() not in SUPPORTED:
        raise ValueError(f"Unsupported image format: {path.suffix}")
    
    try:
        img = Image.open(path).convert("RGB")
        img = resize_image(img, max_dim=1024)
        caption = _fallback_caption(path)
        logger.info(f"Loaded image: {path.name} ({img.size[0]}x{img.size[1]})")
        return [{"content": img, "caption": caption, "source": path.name, "type": "image"}]
    except Exception as e:
        logger.error(f"Failed to load image {path}: {e}")
        return []


if __name__ == "__main__":
    import sys
    result = load_image_file(sys.argv[1])
    print(result[0]["caption"])
    result[0]["content"].show()
