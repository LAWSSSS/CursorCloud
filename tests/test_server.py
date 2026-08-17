"""API-level tests for the FastAPI server."""

from __future__ import annotations

import io

import numpy as np
from fastapi.testclient import TestClient
from PIL import Image

from cursorcloud.server import app

client = TestClient(app)


def _sample_png() -> bytes:
    rgb = (np.random.default_rng(0).integers(0, 256, (12, 12, 3))).astype("uint8")
    out = io.BytesIO()
    Image.fromarray(rgb, mode="RGB").save(out, format="PNG")
    return out.getvalue()


def test_healthz() -> None:
    res = client.get("/healthz")
    assert res.status_code == 200
    body = res.json()
    assert body["status"] == "ok"
    assert "grayscale" in body["operations"]


def test_index_served() -> None:
    res = client.get("/")
    assert res.status_code == 200
    assert "CursorCloud" in res.text


def test_process_endpoint_returns_png() -> None:
    res = client.post(
        "/api/process",
        data={"operation": "edges"},
        files={"file": ("sample.png", _sample_png(), "image/png")},
    )
    assert res.status_code == 200
    assert res.headers["content-type"] == "image/png"
    assert Image.open(io.BytesIO(res.content)).format == "PNG"


def test_unknown_operation_rejected() -> None:
    res = client.post(
        "/api/process",
        data={"operation": "nope"},
        files={"file": ("sample.png", _sample_png(), "image/png")},
    )
    assert res.status_code == 400
