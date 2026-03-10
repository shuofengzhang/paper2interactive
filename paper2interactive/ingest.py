from __future__ import annotations

from pathlib import Path
from pypdf import PdfReader


def extract_pdf_pages(pdf_path: Path) -> list[str]:
    reader = PdfReader(str(pdf_path))
    pages: list[str] = []
    for p in reader.pages:
        pages.append((p.extract_text() or "").strip())
    return pages


def extract_full_text(pdf_path: Path) -> str:
    return "\n\n".join(extract_pdf_pages(pdf_path))
