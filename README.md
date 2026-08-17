# CursorCloud

A minimal computer-vision demo service used to validate the Cloud Agent
development environment end to end. It applies classic image-processing
operations (grayscale, invert, Gaussian blur, Sobel edges) over a FastAPI
HTTP API with a lightweight browser UI. Implemented with NumPy + Pillow only.

## Layout

- `src/cursorcloud/imaging.py` — core image operations (NumPy + Pillow)
- `src/cursorcloud/server.py` — FastAPI app (`/`, `/healthz`, `/api/process`)
- `src/cursorcloud/static/index.html` — browser UI
- `tests/` — pytest unit + API tests
- `scripts/install.sh` — idempotent venv bootstrap (used by `install`)
- `scripts/serve.sh` — start the dev server (used by the `api` terminal)
- `.cursor/environment.json` — Cloud Agent environment definition

## Local development

```bash
bash scripts/install.sh        # create .venv and install pinned deps
bash scripts/serve.sh          # serve on http://localhost:8000
```

## Checks

```bash
.venv/bin/ruff check .         # lint
.venv/bin/pytest               # unit + API tests
```
