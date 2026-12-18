from unittest.mock import AsyncMock

import pymupdf
from fastapi.testclient import TestClient

from app.main import app
from app.schemas.cv import CVProfile
from app.services.cv_analyzer import CVAnalysisNotConfiguredError

client = TestClient(app)


def create_pdf(text: str) -> bytes:
    document = pymupdf.open()
    page = document.new_page()
    page.insert_text((72, 72), text)
    pdf_bytes = document.tobytes()
    document.close()
    return pdf_bytes


def test_analyze_cv_returns_structured_profile(monkeypatch) -> None:
    expected = CVProfile(
        professional_summary="Computer engineering student",
        technical_skills=["Python", "FastAPI"],
        target_roles=["AI Engineer"],
    )
    analyze_mock = AsyncMock(return_value=expected)
    monkeypatch.setattr("app.routers.cv.analyze_cv_text", analyze_mock)

    response = client.post(
        "/api/v1/cv/analyze",
        files={
            "file": (
                "resume.pdf",
                create_pdf("Python FastAPI computer engineering"),
                "application/pdf",
            )
        },
    )

    assert response.status_code == 200
    assert response.json()["technical_skills"] == ["Python", "FastAPI"]
    assert response.json()["target_roles"] == ["AI Engineer"]
    analyze_mock.assert_awaited_once()


def test_analyze_cv_returns_503_when_groq_is_not_configured(monkeypatch) -> None:
    analyze_mock = AsyncMock(
        side_effect=CVAnalysisNotConfiguredError("Groq is not configured.")
    )
    monkeypatch.setattr("app.routers.cv.analyze_cv_text", analyze_mock)

    response = client.post(
        "/api/v1/cv/analyze",
        files={
            "file": (
                "resume.pdf",
                create_pdf("Computer engineering student"),
                "application/pdf",
            )
        },
    )

    assert response.status_code == 503
    assert response.json()["detail"] == "Groq is not configured."


def test_analyze_cv_rejects_non_pdf_filename() -> None:
    response = client.post(
        "/api/v1/cv/analyze",
        files={"file": ("resume.docx", b"not a PDF", "application/octet-stream")},
    )

    assert response.status_code == 415
