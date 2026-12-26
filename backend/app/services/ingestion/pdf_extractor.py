import io
import re
from dataclasses import dataclass, field

import pymupdf
import pdfplumber


@dataclass
class ExtractedBlock:
    page_number: int
    section_title: str | None
    text: str
    source_type: str = "text"  # text | table


@dataclass
class ExtractedDocument:
    page_count: int
    pages_text: list[tuple[int, str]] = field(default_factory=list)
    blocks: list[ExtractedBlock] = field(default_factory=list)


def _infer_section_title(page_text: str) -> str | None:
    """Infer a concise section heading from the top non-empty lines of a PDF page."""
    for line in page_text.splitlines():
        cleaned = re.sub(r"\s+", " ", line).strip()
        if 4 <= len(cleaned) <= 110 and not cleaned.endswith("."):
            return cleaned
    return None


def _format_table_rows(table: list[list[str | None]]) -> str:
    """Format an extracted PDFPlumber table into a readable Markdown-style text block."""
    cleaned_rows: list[list[str]] = []
    for row in table:
        if not row:
            continue
        cells = [re.sub(r"\s+", " ", (cell or "")).strip() for cell in row]
        if any(cells):
            cleaned_rows.append(cells)

    if not cleaned_rows:
        return ""

    lines = [" | ".join(cleaned_rows[0])]
    if len(cleaned_rows) > 1:
        lines.append(" | ".join(["---"] * len(cleaned_rows[0])))
        for row in cleaned_rows[1:]:
            lines.append(" | ".join(row))
    return "\n".join(lines)


def extract_pdf_content(pdf_bytes: bytes) -> ExtractedDocument:
    """
    Extract page-numbered text using PyMuPDF and structured tables using PDFPlumber.
    Preserves exact 1-based page numbers for downstream citation verification.
    """
    pages_text: list[tuple[int, str]] = []
    blocks: list[ExtractedBlock] = []

    with pymupdf.open(stream=pdf_bytes, filetype="pdf") as fitz_doc:
        page_count = fitz_doc.page_count
        for idx in range(page_count):
            page_num = idx + 1
            raw_text = fitz_doc[idx].get_text("text") or ""
            normalized_text = re.sub(r"\n{3,}", "\n\n", raw_text).strip()
            pages_text.append((page_num, normalized_text))
            if normalized_text:
                blocks.append(
                    ExtractedBlock(
                        page_number=page_num,
                        section_title=_infer_section_title(normalized_text),
                        text=normalized_text,
                        source_type="text",
                    )
                )

    # Secondary structured table pass with PDFPlumber
    try:
        with pdfplumber.open(io.BytesIO(pdf_bytes)) as plumber_pdf:
            for idx, page in enumerate(plumber_pdf.pages):
                page_num = idx + 1
                tables = page.extract_tables() or []
                section_title = _infer_section_title(pages_text[idx][1]) if idx < len(pages_text) else None
                for t_idx, table in enumerate(tables, start=1):
                    formatted = _format_table_rows(table)
                    if formatted:
                        blocks.append(
                            ExtractedBlock(
                                page_number=page_num,
                                section_title=section_title or f"Table {t_idx}",
                                text=f"[Extracted Table - Page {page_num}]\n{formatted}",
                                source_type="table",
                            )
                        )
    except Exception:
        # Table extraction failures should never break primary PyMuPDF text ingestion
        pass

    return ExtractedDocument(page_count=page_count, pages_text=pages_text, blocks=blocks)
