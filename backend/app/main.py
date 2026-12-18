from fastapi import FastAPI

app = FastAPI(
    title="PFE Opportunity Assistant API",
    description="AI-assisted discovery and matching of final-year internship opportunities.",
    version="0.1.0",
)


@app.get("/", tags=["status"])
async def root() -> dict[str, str]:
    return {"name": "PFE Opportunity Assistant API", "status": "running"}


@app.get("/health", tags=["status"])
async def health() -> dict[str, str]:
    return {"status": "healthy"}
