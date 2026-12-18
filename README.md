# PFE Opportunity Assistant

An AI-assisted platform to discover, evaluate, and prepare applications for final-year project (PFE) opportunities. The project is designed to run without a database: structured local JSON files and uploaded documents will be used for persistence.

## Current status

The FastAPI service provides health endpoints and an initial CV PDF text-extraction endpoint. Opportunity collection, AI profile analysis, semantic matching, and application drafting will be added incrementally.

## Technology

- **API:** FastAPI + Python 3.12
- **LLM:** Groq API (server-side only)
- **AI workflow:** LangGraph (planned)
- **Document parsing:** PyMuPDF (planned)
- **Persistence:** local JSON and files; no database
- **Packaging:** Docker and Docker Compose

## Run locally

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# Linux/macOS: source .venv/bin/activate
python -m pip install -r backend/requirements-dev.txt
cp .env.example .env  # PowerShell: Copy-Item .env.example .env
uvicorn app.main:app --app-dir backend --reload
```

API documentation: http://127.0.0.1:8000/docs  
Health check: http://127.0.0.1:8000/health  
CV text extraction: `POST /api/v1/cv/extract` (multipart form field: `file`; PDF only, maximum 10 MB). Files are processed in memory and are not saved. Scanned/image-only PDFs are not supported until OCR is added.

Set `GROQ_API_KEY` in the local `.env` file when Groq-powered features are introduced. Never commit `.env` or expose the key in frontend code.

## Run tests and lint

```bash
pytest -q
ruff check backend
ruff format --check backend
```

## Docker

```bash
cp .env.example .env
# Add your GROQ_API_KEY to .env when needed
docker compose up --build
```

## Continuous integration

GitHub Actions runs on pushes to branches, pull requests targeting `main`, and manual dispatch. It:

1. Installs Python dependencies.
2. Runs Ruff lint and formatting checks.
3. Runs the pytest suite.
4. Builds the Docker image to validate the container configuration, without publishing it.

This repository currently uses **CI only**. There is no automatic deployment, no image publishing to GHCR, and no deployment credentials are required. The workflow does not need the Groq API key because the tests and Docker build do not call Groq.

## Secrets

- Local development: put `GROQ_API_KEY` in `.env`.
- If a future workflow needs to call Groq, add `GROQ_API_KEY` under **Settings → Secrets and variables → Actions**. Do not put the key in source code, workflow YAML, Docker build arguments, or frontend environment variables.
