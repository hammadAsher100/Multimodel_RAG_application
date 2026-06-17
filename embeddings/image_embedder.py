"""
Generate image embeddings using OpenAI CLIP.
Uses singleton pattern — model + processor load once per process.
"""

import numpy as np
import torch
from PIL import Image
from transformers import CLIPProcessor, CLIPModel
from config.settings import IMAGE_MODEL
from utils.logger import get_logger

logger = get_logger(__name__)

_model: CLIPModel | None = None
_processor: CLIPProcessor | None = None


def _get_model():
    global _model, _processor
    if _model is None:
        logger.info(f"Loading image embedding model: {IMAGE_MODEL}")
        _model = CLIPModel.from_pretrained(IMAGE_MODEL)
        _processor = CLIPProcessor.from_pretrained(IMAGE_MODEL)
        _model.eval()
    return _model, _processor


def embed_images(images: list[Image.Image]) -> np.ndarray:
    """
    Embed a list of PIL Images using CLIP.
    Returns: float32 array of shape (N, 512), L2-normalized.
    """
    if not images:
        return np.empty((0,), dtype=np.float32)
    model, processor = _get_model()
    inputs = processor(images=images, return_tensors="pt", padding=True)
    with torch.no_grad():
        features = model.get_image_features(**inputs)
    features = features / features.norm(dim=-1, keepdim=True)  # L2 normalize
    return features.cpu().numpy().astype(np.float32)
