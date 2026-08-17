"""Unit tests for the core image-processing operations."""

from __future__ import annotations

import io

import numpy as np
import pytest
from PIL import Image

from cursorcloud.imaging import OPERATIONS, process_image


def _sample_png() -> bytes:
    """A small deterministic RGB gradient encoded as PNG."""
    height, width = 16, 24
    rgb = np.zeros((height, width, 3), dtype=np.uint8)
    rgb[:, :, 0] = np.linspace(0, 255, width, dtype=np.uint8)[None, :]
    rgb[:, :, 1] = np.linspace(0, 255, height, dtype=np.uint8)[:, None]
    rgb[:, :, 2] = 128
    out = io.BytesIO()
    Image.fromarray(rgb, mode="RGB").save(out, format="PNG")
    return out.getvalue()


@pytest.mark.parametrize("operation", sorted(OPERATIONS))
def test_process_image_returns_same_size_png(operation: str) -> None:
    src = _sample_png()
    result = process_image(src, operation)

    src_img = Image.open(io.BytesIO(src))
    out_img = Image.open(io.BytesIO(result))
    assert out_img.format == "PNG"
    assert out_img.size == src_img.size


def test_grayscale_channels_are_equal() -> None:
    result = process_image(_sample_png(), "grayscale")
    arr = np.asarray(Image.open(io.BytesIO(result)).convert("RGB"))
    assert np.array_equal(arr[:, :, 0], arr[:, :, 1])
    assert np.array_equal(arr[:, :, 1], arr[:, :, 2])


def test_invert_is_involution() -> None:
    once = process_image(_sample_png(), "invert")
    twice = process_image(once, "invert")
    original = np.asarray(Image.open(io.BytesIO(_sample_png())).convert("RGB"))
    restored = np.asarray(Image.open(io.BytesIO(twice)).convert("RGB"))
    assert np.array_equal(original, restored)


def test_unknown_operation_raises() -> None:
    with pytest.raises(KeyError):
        process_image(_sample_png(), "does-not-exist")


def test_invalid_bytes_raise_value_error() -> None:
    with pytest.raises(ValueError):
        process_image(b"not an image", "grayscale")
