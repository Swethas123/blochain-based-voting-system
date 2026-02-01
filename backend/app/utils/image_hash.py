"""
Face image hash for MVP verification.
We store ONLY a hash of the image (not the image itself).
MVP: simple hash of image bytes; future: perceptual hash for tolerance to minor changes.
"""
import hashlib
import base64
from io import BytesIO


def compute_image_hash(image_data: bytes) -> str:
    """
    Compute SHA-256 hash of image bytes.
    MVP: raw bytes hash. Future scope: perceptual hash (e.g. pHash) for slight lighting/angle changes.
    """
    return hashlib.sha256(image_data).hexdigest()


def compute_image_hash_from_base64(b64: str) -> str:
    """Decode base64 image and return hash. Frontend sends image as base64."""
    try:
        data = base64.b64decode(b64)
        return compute_image_hash(data)
    except Exception:
        raise ValueError("Invalid base64 image data")
