# PFE Opportunity Assistant

An AI-assisted platform to discover, evaluate, and prepare applications for final-year project (PFE) opportunities. The project is designed to run without a database: uploaded CVs are processed in memory and no user data is persisted by the API.

## Current status

The FastAPI backend currently provides:
- Health endpoints.
- PDF CV text extraction.
- Groq-powered CV analysis that returns a validated structured profile.

Opportunity collection, CV-to-opportunity matching, application drafting, and the frontend are planned next.

## Technology

- **API:** FastAPI + Python 3.12
- **LLM:** Groq API (server-side only)
- **AI workflow:** LangGraph (planned)
- **Document parsing:** PyMuPDF
- **Validation:** Pydantic
- **Persistence:** none; CVs are processed in memory
- **Packaging:** Docker and Docker Compose

## Configuration

Copy `.env.example` to `.env` and add your Groq API key:

```bash
cp .env.example .env
# Windows PowerShell: Copy-Item .env.example .env
```

Available variables:
- `GROQ_API_KEY`: required for CV analysis.
- `GROQ_MODEL`: Groq model identifier; defaults to `openai/gpt-oss-20b`.
- `GROQ_TIMEOUT_SECONDS`: request timeout; defaults to 30 seconds.

Never commit `.env`, put the API key in source code, or expose it in frontend code.

## Run locally

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# Linux/macOS: source .venv/bin/activate
python -m pip install -r backend/requirements-dev.txt
uvicorn app.main:app --app-dir backend --reload
```

API documentation: http://127.0.0.1:8000/docs  
Health check: http://127.0.0.1:8000/health

### CV endpoints

- `POST /api/v1/cv/extract`: extract selectable text from a PDF. Multipart form field: `file`.
- `POST /api/v1/cv/analyze`: extract a PDF and analyze its contents with Groq. Multipart form field: `file`.

Both endpoints accept PDF files up to 10 MB. Files are processed in memory and are not saved. Scanned/image-only PDFs are not supported until OCR is added. The analysis endpoint returns a structured profile and does not claim facts that are absent from the CV.

## Run tests and lint

```bash
pytest -q
ruff check backend
ruff format --check backend
```

## Docker

```bash
cp .env.example .env
# Add your GROQ_API_KEY to .env
docker compose up --build
```

## Continuous integration

GitHub Actions runs on pushes to branches, pull requests targeting `main`, and manual dispatch. It:
1. Installs Python dependencies.
2. Runs Ruff lint and formatting checks.
3. Runs the pytest suite.
4. Builds the Docker image to validate the container configuration, without publishing it.

This repository currently uses **CI only**. There is no automatic deployment and no image publishing.

The CI workflow does not need the Groq API key: tests mock the external Groq call, and the Docker build does not call the API.
