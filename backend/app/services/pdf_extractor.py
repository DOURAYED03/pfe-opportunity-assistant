from dataclasses import dataclass

import pymupdf

MAX_PDF_SIZE_BYTES = 10 * 1024 * 1024


class PDFExtractionError(ValueError):
    """Raised when a PDF cannot be safely processed or contains no extractable text."""


class PDFTooLargeError(ValueError):
    """Raised when an uploaded PDF exceeds the configured size limit."""


@dataclass(frozen=True)
class PDFExtractionResult:
    text: str
    page_count: int


def extract_pdf_text(pdf_bytes: bytes) -> PDFExtractionResult:
    """Extract text from an in-memory PDF without writing it to disk."""
    if not pdf_bytes:
        raise PDFExtractionError("The uploaded file is empty.")

    if len(pdf_bytes) > MAX_PDF_SIZE_BYTES:
        raise PDFTooLargeError("The PDF exceeds the 10 MB upload limit.")

    try:
        with pymupdf.open(stream=pdf_bytes, filetype="pdf") as document:
            if document.needs_pass:
                raise PDFExtractionError("Password-protected PDFs are not supported.")

            page_text = [page.get_text("text").strip() for page in document]
            extracted_text = "\n\n".join(text for text in page_text if text)

            if not extracted_text:
                raise PDFExtractionError(
                    "No selectable text was found. Scanned PDFs require OCR, "
                    "which is not supported yet."
                )

            return PDFExtractionResult(
                text=extracted_text,
                page_count=len(document),
            )
    except PDFExtractionError:
        raise
    except (pymupdf.FileDataError, pymupdf.EmptyFileError, RuntimeError) as exc:
        raise PDFExtractionError("The uploaded file is not a valid, readable PDF.") from exc
