"""
PIL / image helper utilities.
"""

import base64
from io import BytesIO
from PIL import Image

def pil_to_base64(image: Image.Image, fmt: str = "PNG") -> str:
    """Convert a PIL Image to a base64-encoded string."""
    buffer = BytesIO()
    image.save(buffer, format=fmt)
    return base64.b64encode(buffer.getvalue()).decode("utf-8")

def base64_to_pil(b64_str: str) -> Image.Image:
    """Convert a base64-encoded string back to a PIL Image."""
    return Image.open(BytesIO(base64.b64decode(b64_str)))

def resize_image(image: Image.Image, max_dim: int = 1024) -> Image.Image:
    """Proportionally resize image so the longer side is at most max_dim pixels."""
    w, h = image.size
    if max(w, h) <= max_dim:
        return image
    scale = max_dim / max(w, h)
    return image.resize((int(w * scale), int(h * scale)), Image.LANCZOS)
