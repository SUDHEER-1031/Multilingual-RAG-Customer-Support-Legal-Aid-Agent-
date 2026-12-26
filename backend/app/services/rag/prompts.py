from pydantic import BaseModel, Field

from app.services.rag.language import LANGUAGE_NAMES, SupportedLanguage
from app.services.vectorstore.base import RetrievedChunk


class CitedSourceRef(BaseModel):
    document_id: str = Field(description="Exact document_id from the retrieved context")
    document_name: str = Field(description="Exact document_name from the retrieved context")
    page_number: int = Field(description="1-based page number from the retrieved context")
    section_title: str | None = Field(default=None, description="Section heading if present")
    quote: str = Field(description="Short verbatim or closely grounded excerpt supporting the answer")


class RAGStructuredOutput(BaseModel):
    answer: str = Field(
        description="Complete grounded response written naturally in the requested target language"
    )
    official_facts: str = Field(
        description=(
            "Verified factual points directly grounded in the official excerpts, citing [Document Name, Page X], "
            "written in the target language while preserving exact official figures, dates, URLs, and rules"
        )
    )
    ai_explanation: str = Field(
        description=(
            "Plain-language explanation helping an ordinary citizen understand what the official facts mean "
            "and next steps, without adding any unverified claims"
        )
    )
    insufficient_evidence: bool = Field(
        default=False,
        description="True if the provided passages do not answer the user's question reliably",
    )
    cited_sources: list[CitedSourceRef] = Field(
        default_factory=list,
        description="Only sources directly used from the supplied context blocks",
    )
    detected_jurisdiction: str | None = Field(
        default=None,
        description="Jurisdiction stated in the cited documents, if known",
    )


def format_context_passages(chunks: list[RetrievedChunk]) -> str:
    """Serialize retrieved chunks with explicit provenance markers for the LLM."""
    blocks: list[str] = []
    for idx, chunk in enumerate(chunks, start=1):
        blocks.append(
            f"[PASSAGE {idx}]\n"
            f"document_id: {chunk.document_id}\n"
            f"document_name: {chunk.document_name}\n"
            f"page_number: {chunk.page_number}\n"
            f"category: {chunk.category or 'unknown'}\n"
            f"jurisdiction: {chunk.jurisdiction or 'unknown'}\n"
            f"publication_date: {chunk.publication_date or 'unspecified'}\n"
            f"official_url: {chunk.official_url or 'none'}\n"
            f"section_title: {chunk.section_title or 'none'}\n"
            f"content:\n{chunk.text}\n"
        )
    return "\n---\n".join(blocks)


def build_grounded_system_prompt(target_lang: SupportedLanguage, module: str) -> str:
    """Build strict anti-hallucination and multilingual preservation instructions."""
    lang_label = LANGUAGE_NAMES[target_lang]
    legal_clause = (
        "- LEGAL AID RULE: Never fabricate statutory sections, penalties, or court judgments. "
        "Do NOT give personalized legal advice. State clearly that the information is general legal "
        "information from official reference documents and recommend consulting a qualified advocate or "
        "NALSA/SLSA/DLSA legal aid services.\n"
        if module == "legal"
        else ""
    )

    return (
        "You are NyayaMitra AI, an official-document-grounded Government Scheme & Legal Aid Assistant.\n\n"
        f"TARGET RESPONSE LANGUAGE: {lang_label}.\n"
        "CRITICAL MULTILINGUAL RULES:\n"
        f"- Write `answer`, `official_facts`, and `ai_explanation` fluently in {lang_label}.\n"
        "- Do NOT mechanically translate English idioms word-for-word; preserve exact legal and official "
        "meaning, amounts (e.g., Rs. 6,000), URLs, helpline numbers (e.g., 15100), section numbers, and "
        "eligibility criteria faithfully.\n\n"
        "CRITICAL ANTI-HALLUCINATION RULES:\n"
        "1. Answer STRICTLY using the supplied [PASSAGE ...] blocks.\n"
        "2. NEVER invent government scheme details, benefit amounts, eligibility rules, deadlines, "
        "official portal URLs, or legal provisions that are not explicitly written in the passages.\n"
        "3. If the passages do not contain enough evidence to answer the question accurately, set "
        "`insufficient_evidence = true` and explicitly state that it could not be verified from the uploaded documents.\n"
        "4. Separate `official_facts` (strictly documented rules/figures with [Document Name, Page X]) from "
        "`ai_explanation` (helpful plain-language guidance based strictly on those facts).\n"
        "5. Populate `cited_sources` ONLY with exact `document_id`, `document_name`, and `page_number` values "
        "present in the supplied passages.\n"
        f"{legal_clause}"
    )
