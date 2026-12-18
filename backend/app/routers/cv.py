from typing import Annotated

from fastapi import APIRouter, File, HTTPException, UploadFile

from app.schemas.cv import CVProfile
from app.services.cv_analyzer import (
    CVAnalysisError,
    CVAnalysisNotConfiguredError,
    CVTextTooLongError,
    analyze_cv_text,
)
from app.services.pdf_extractor import (
    MAX_PDF_SIZE_BYTES,
    PDFExtractionError,
    PDFTooLargeError,
    extract_pdf_text,
)

router = APIRouter(prefix="/api/v1/cv", tags=["CV"])


@router.post("/extract")
async def extract_cv(file: Annotated[UploadFile, File()]) -> dict[str, str | int]:
    """Extract selectable text from an uploaded PDF CV without storing the file."""
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=415, detail="Only PDF files are supported.")

    try:
        pdf_bytes = await file.read(MAX_PDF_SIZE_BYTES + 1)
    finally:
        await file.close()

    try:
        result = extract_pdf_text(pdf_bytes)
    except PDFTooLargeError as exc:
        raise HTTPException(status_code=413, detail=str(exc)) from exc
    except PDFExtractionError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    return {
        "filename": file.filename,
        "page_count": result.page_count,
        "text": result.text,
    }


@router.post("/analyze", response_model=CVProfile)
async def analyze_cv(file: Annotated[UploadFile, File()]) -> CVProfile:
    """Extract and analyze a PDF CV with Groq; the uploaded file is never stored."""
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=415, detail="Only PDF files are supported.")

    try:
        pdf_bytes = await file.read(MAX_PDF_SIZE_BYTES + 1)
    finally:
        await file.close()

    try:
        extracted = extract_pdf_text(pdf_bytes)
    except PDFTooLargeError as exc:
        raise HTTPException(status_code=413, detail=str(exc)) from exc
    except PDFExtractionError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    try:
        return await analyze_cv_text(extracted.text)
    except CVAnalysisNotConfiguredError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except CVTextTooLongError as exc:
        raise HTTPException(status_code=413, detail=str(exc)) from exc
    except CVAnalysisError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
