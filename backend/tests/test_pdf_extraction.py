import pymupdf
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def create_pdf(text: str) -> bytes:
    document = pymupdf.open()
    page = document.new_page()
    page.insert_text((72, 72), text)
    pdf_bytes = document.tobytes()
    document.close()
    return pdf_bytes


def test_extract_cv_text_from_pdf() -> None:
    response = client.post(
        "/api/v1/cv/extract",
        files={
            "file": (
                "resume.pdf",
                create_pdf("Python FastAPI machine learning"),
                "application/pdf",
            )
        },
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["filename"] == "resume.pdf"
    assert payload["page_count"] == 1
    assert "Python FastAPI machine learning" in payload["text"]


def test_reject_non_pdf_filename() -> None:
    response = client.post(
        "/api/v1/cv/extract",
        files={"file": ("resume.docx", b"not a PDF", "application/octet-stream")},
    )

    assert response.status_code == 415


def test_reject_invalid_pdf_content() -> None:
    response = client.post(
        "/api/v1/cv/extract",
        files={"file": ("resume.pdf", b"not a PDF", "application/pdf")},
    )

    assert response.status_code == 422
