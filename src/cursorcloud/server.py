"""FastAPI application exposing the image-processing operations.

Run locally with:

    PYTHONPATH=src python -m uvicorn cursorcloud.server:app --host 0.0.0.0 --port 8000
"""

from __future__ import annotations

import logging
from pathlib import Path

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse, Response

from cursorcloud import __version__
from cursorcloud.imaging import OPERATIONS, process_image

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
logger = logging.getLogger("cursorcloud.server")

STATIC_DIR = Path(__file__).parent / "static"

app = FastAPI(title="CursorCloud CV Demo", version=__version__)


@app.get("/healthz")
def healthz() -> dict[str, object]:
    """Liveness probe used by the environment start/readiness checks."""
    return {"status": "ok", "version": __version__, "operations": sorted(OPERATIONS)}


@app.get("/")
def index() -> FileResponse:
    """Serve the single-page browser UI."""
    return FileResponse(STATIC_DIR / "index.html")


@app.post("/api/process")
async def process(operation: str = Form(...), file: UploadFile = File(...)) -> Response:
    """Apply ``operation`` to the uploaded image and return a PNG."""
    if operation not in OPERATIONS:
        raise HTTPException(status_code=400, detail=f"unknown operation: {operation}")

    data = await file.read()
    if not data:
        raise HTTPException(status_code=400, detail="empty upload")

    try:
        png = process_image(data, operation)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return Response(content=png, media_type="image/png")
