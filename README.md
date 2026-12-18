# PFE Opportunity Assistant

An AI-assisted platform to discover, evaluate, and prepare applications for final-year project (PFE) opportunities. The project is designed to run without a database: structured local JSON files and uploaded documents will be used for persistence.

## Current status

The initial FastAPI service is available with health endpoints. Opportunity collection, CV parsing, semantic matching, and application drafting will be added incrementally.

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

## CI/CD

GitHub Actions runs on pull requests targeting `main`, pushes to `main`, and manual dispatch:

1. Installs Python dependencies.
2. Runs Ruff lint and formatting checks.
3. Runs the pytest suite.
4. Builds the Docker image.
5. On pushes to `main` only, publishes the image to GitHub Container Registry (GHCR), tagged `latest` and with the commit SHA.

The workflow uses GitHub's automatically provided `GITHUB_TOKEN`; no Groq secret is needed to run tests or build the image. A deployment to a VPS or hosting provider is a separate final CD step and requires choosing the target and configuring deployment credentials as GitHub Actions secrets.

## Secrets

- Local development: put `GROQ_API_KEY` in `.env`.
- GitHub: add `GROQ_API_KEY` under **Settings → Secrets and variables → Actions** when workflows need to call Groq. Do not put the key in source code, workflow YAML, Docker build arguments, or frontend environment variables.
