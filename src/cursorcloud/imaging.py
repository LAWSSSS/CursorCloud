"""Core image-processing operations.

These are deliberately implemented with NumPy + Pillow only, so the
package installs from pure pip wheels and runs anywhere without native
system dependencies or large model downloads.
"""

from __future__ import annotations

import io
import logging
from collections.abc import Callable

import numpy as np
from PIL import Image

logger = logging.getLogger(__name__)

# Public registry of supported operations. Keys are the identifiers used
# by the HTTP API and UI; values are the transform functions.
Operation = Callable[[np.ndarray], np.ndarray]


def _to_gray(rgb: np.ndarray) -> np.ndarray:
    """Convert an HxWx3 uint8 RGB array to an HxW float32 luminance array."""
    weights = np.array([0.299, 0.587, 0.114], dtype=np.float32)
    return rgb.astype(np.float32) @ weights


def grayscale(rgb: np.ndarray) -> np.ndarray:
    """Return a grayscale version of an RGB image as an HxWx3 uint8 array."""
    gray = _to_gray(rgb).clip(0, 255).astype(np.uint8)
    return np.repeat(gray[:, :, None], 3, axis=2)


def invert(rgb: np.ndarray) -> np.ndarray:
    """Photographic negative: invert each channel."""
    return (255 - rgb).astype(np.uint8)


def _gaussian_kernel(radius: int = 2, sigma: float = 1.5) -> np.ndarray:
    """Build a normalized 2D Gaussian kernel."""
    ax = np.arange(-radius, radius + 1, dtype=np.float32)
    gauss = np.exp(-(ax**2) / (2.0 * sigma**2))
    kernel = np.outer(gauss, gauss)
    return kernel / kernel.sum()


def _convolve2d(channel: np.ndarray, kernel: np.ndarray) -> np.ndarray:
    """Convolve a single 2D channel with a small kernel using edge padding.

    Uses an explicit sliding-window sum. Kernels here are tiny (<=5x5), so a
    vectorized shift-and-accumulate over kernel taps is fast and dependency-free.
    """
    kh, kw = kernel.shape
    pad_h, pad_w = kh // 2, kw // 2
    padded = np.pad(channel, ((pad_h, pad_h), (pad_w, pad_w)), mode="edge")
    out = np.zeros_like(channel, dtype=np.float32)
    for i in range(kh):
        for j in range(kw):
            out += kernel[i, j] * padded[i : i + channel.shape[0], j : j + channel.shape[1]]
    return out


def blur(rgb: np.ndarray) -> np.ndarray:
    """Apply a Gaussian blur to each channel independently."""
    kernel = _gaussian_kernel()
    channels = [_convolve2d(rgb[:, :, c].astype(np.float32), kernel) for c in range(3)]
    stacked = np.stack(channels, axis=2)
    return stacked.clip(0, 255).astype(np.uint8)


def edges(rgb: np.ndarray) -> np.ndarray:
    """Sobel edge-magnitude detector on the luminance channel."""
    gray = _to_gray(rgb)
    sobel_x = np.array([[-1, 0, 1], [-2, 0, 2], [-1, 0, 1]], dtype=np.float32)
    sobel_y = sobel_x.T
    gx = _convolve2d(gray, sobel_x)
    gy = _convolve2d(gray, sobel_y)
    magnitude = np.hypot(gx, gy)
    if magnitude.max() > 0:
        magnitude = magnitude / magnitude.max() * 255.0
    mag = magnitude.clip(0, 255).astype(np.uint8)
    return np.repeat(mag[:, :, None], 3, axis=2)


OPERATIONS: dict[str, Operation] = {
    "grayscale": grayscale,
    "invert": invert,
    "blur": blur,
    "edges": edges,
}


def process_image(data: bytes, operation: str) -> bytes:
    """Decode image bytes, apply ``operation``, and re-encode as PNG.

    Raises:
        KeyError: if ``operation`` is not a registered operation.
        ValueError: if the input bytes cannot be decoded as an image.
    """
    if operation not in OPERATIONS:
        raise KeyError(operation)

    try:
        image = Image.open(io.BytesIO(data)).convert("RGB")
    except Exception as exc:  # Pillow raises a variety of decode errors.
        raise ValueError(f"could not decode image: {exc}") from exc

    rgb = np.asarray(image, dtype=np.uint8)
    logger.info("processing image: op=%s shape=%s", operation, rgb.shape)
    result = OPERATIONS[operation](rgb)

    out = io.BytesIO()
    Image.fromarray(result, mode="RGB").save(out, format="PNG")
    return out.getvalue()
