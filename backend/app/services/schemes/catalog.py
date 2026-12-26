import re
import uuid
from typing import Any

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI
from pydantic import BaseModel, Field

from app.core.config import get_settings
from app.core.exceptions import ServiceNotConfiguredError
from app.db.models import Document, Scheme
from app.schemas.scheme import EligibilityCriterionSchema
from app.services.ingestion.pdf_extractor import ExtractedDocument


class ExtractedSchemePayload(BaseModel):
    name: str
    category: str = "welfare"
    summary: str
    benefits: str = ""
    eligibility_criteria: list[EligibilityCriterionSchema] = Field(default_factory=list)
    required_documents: list[str] = Field(default_factory=list)
    application_steps: list[str] = Field(default_factory=list)
    official_url: str | None = None
    source_pages: list[int] = Field(default_factory=list)


def slugify_scheme_name(name: str, unique_suffix: str | None = None) -> str:
    base = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")[:120] or "scheme"
    if unique_suffix:
        return f"{base}-{unique_suffix[:8]}"
    return base


def extract_scheme_from_document_text_llm(
    document: Document,
    pages_text: list[tuple[int, str]],
) -> ExtractedSchemePayload:
    """Use OpenAI structured output to extract grounded scheme metadata from an uploaded PDF."""
    settings = get_settings()
    api_key = settings.openai_api_key.strip()
    if not api_key or api_key.startswith("your-"):
        raise ServiceNotConfiguredError("OpenAI Scheme Extractor", "OPENAI_API_KEY")

    joined = "\n\n".join(f"[Page {p}]\n{txt}" for p, txt in pages_text if txt.strip())
    llm = ChatOpenAI(api_key=api_key, model=settings.openai_chat_model, temperature=0.0)
    structured = llm.with_structured_output(ExtractedSchemePayload)

    system_msg = (
        "Extract government scheme facts strictly from the provided official PDF pages. "
        "NEVER invent official URLs, benefits, documents, or eligibility criteria not explicitly written. "
        "For `eligibility_criteria`, produce clear interactive yes/no or numeric questions mapped to the "
        "documented rules with `source_page`."
    )
    user_msg = f"Document Title: {document.title}\nJurisdiction: {document.jurisdiction}\n\n{joined[:16000]}"
    result = structured.invoke([SystemMessage(content=system_msg), HumanMessage(content=user_msg)])
    assert isinstance(result, ExtractedSchemePayload)
    return result


def extract_scheme_deterministically_from_document(
    document: Document,
    extracted: ExtractedDocument,
) -> ExtractedSchemePayload:
    """
    Parse structured scheme sections literally present in extracted PDF text & tables without calling an LLM.
    Never invents missing fields; extracts URLs, numbered steps, and bulleted eligibility/docs.
    """
    pages_text = extracted.pages_text
    full_text = "\n".join(txt for _, txt in pages_text)
    urls = re.findall(r"https?://[^\s\)\]>]+", full_text)
    official_url = document.official_url or (urls[0] if urls else None)

    lines = [re.sub(r"\s+", " ", ln).strip() for ln in full_text.splitlines() if ln.strip()]
    summary = " ".join(lines[2:6])[:600] if len(lines) > 3 else (lines[0] if lines else document.title)

    benefits_lines = [
        ln for ln in lines if any(k in ln.lower() for k in ("rs.", "inr", "benefit", "support", "installment", "subsidy", "free"))
    ]
    benefits = " ".join(benefits_lines[:3])[:500]

    req_docs: list[str] = []
    steps: list[str] = []
    criteria: list[EligibilityCriterionSchema] = []

    # 1. Extract table-backed required documents from PDFPlumber blocks
    for block in extracted.blocks:
        if block.source_type != "table":
            continue
        table_lines = [ln.strip() for ln in block.text.splitlines() if "|" in ln]
        if not table_lines:
            continue
        header_low = table_lines[0].lower()
        if "document" in header_low or "purpose" in header_low:
            for row in table_lines[1:]:
                if set(row.replace("|", "").replace("-", "").strip()) == set():
                    continue
                first_col = row.split("|")[0].strip()
                if first_col and first_col not in req_docs:
                    req_docs.append(first_col)

    in_docs = False
    for ln in lines:
        low = ln.lower()
        if "required documents" in low or "documents checklist" in low:
            in_docs = True
            continue
        if "application steps" in low or "how to apply" in low:
            in_docs = False
            continue

        if ln.lower().startswith("step "):
            steps.append(ln)
        elif in_docs and "|" in ln and not low.startswith("document |"):
            doc_item = ln.split("|")[0].strip()
            if doc_item and doc_item not in req_docs:
                req_docs.append(doc_item)
        elif ln.startswith("- ") and ("eligib" in full_text.lower() or "aadhaar" in low or "land" in low or "income" in low):
            clean_rule = ln.lstrip("- ").strip()
            idx = len(criteria) + 1
            criteria.append(
                EligibilityCriterionSchema(
                    key=f"criterion_{idx}",
                    question=f"Does your situation match this documented requirement: {clean_rule}",
                    field_type="boolean",
                    expected_rule=clean_rule,
                    required_value=True,
                    source_page=1,
                )
            )

    pages = [p for p, txt in pages_text if txt.strip()]
    return ExtractedSchemePayload(
        name=document.title,
        category=document.category,
        summary=summary,
        benefits=benefits,
        eligibility_criteria=criteria[:8],
        required_documents=req_docs[:12],
        application_steps=steps[:10],
        official_url=official_url,
        source_pages=pages,
    )


def upsert_scheme_record(
    db,
    *,
    document: Document,
    payload: ExtractedSchemePayload | dict[str, Any],
) -> Scheme:
    """Create or update a Scheme record backed by a real uploaded Document."""
    data = payload.model_dump() if isinstance(payload, ExtractedSchemePayload) else payload
    existing = db.query(Scheme).filter(Scheme.document_id == document.id, Scheme.name == data["name"]).first()
    criteria_dicts = [
        c.model_dump() if hasattr(c, "model_dump") else dict(c)
        for c in data.get("eligibility_criteria", [])
    ]

    if existing:
        existing.category = data.get("category", document.category)
        existing.jurisdiction = data.get("jurisdiction", document.jurisdiction)
        existing.summary = data["summary"]
        existing.benefits = data.get("benefits", "")
        existing.eligibility_criteria = criteria_dicts
        existing.required_documents = list(data.get("required_documents", []))
        existing.application_steps = list(data.get("application_steps", []))
        existing.official_url = data.get("official_url") or document.official_url
        existing.source_pages = list(data.get("source_pages", []))
        db.add(existing)
        db.commit()
        db.refresh(existing)
        return existing

    scheme = Scheme(
        document_id=document.id,
        name=data["name"],
        slug=slugify_scheme_name(data["name"], str(uuid.uuid4())),
        category=data.get("category", document.category),
        jurisdiction=data.get("jurisdiction", document.jurisdiction),
        summary=data["summary"],
        benefits=data.get("benefits", ""),
        eligibility_criteria=criteria_dicts,
        required_documents=list(data.get("required_documents", [])),
        application_steps=list(data.get("application_steps", [])),
        official_url=data.get("official_url") or document.official_url,
        source_pages=list(data.get("source_pages", [])),
    )
    db.add(scheme)
    db.commit()
    db.refresh(scheme)
    return scheme
