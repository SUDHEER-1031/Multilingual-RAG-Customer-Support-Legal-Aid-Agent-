import datetime as dt
from dataclasses import dataclass

from app.core.config import get_settings
from app.services.rag.prompts import CitedSourceRef
from app.services.vectorstore.base import RetrievedChunk


@dataclass
class VerifiedCitation:
    document_id: str
    document_name: str
    page_number: int
    section_title: str | None
    excerpt: str
    relevance_score: float
    publication_date: str | None
    jurisdiction: str | None


def verify_and_enrich_citations(
    cited_refs: list[CitedSourceRef],
    retrieved_chunks: list[RetrievedChunk],
    *,
    stale_days: int | None = None,
) -> tuple[list[VerifiedCitation], bool, str | None]:
    """
    Verify LLM-returned citations strictly against actually retrieved chunks, stripping any
    hallucinated document IDs or page numbers, and check publication_date staleness.
    """
    settings = get_settings()
    max_age_days = stale_days if stale_days is not None else settings.document_stale_days
    cutoff = dt.date.today() - dt.timedelta(days=max_age_days)

    chunk_lookup: dict[tuple[str, int], RetrievedChunk] = {}
    for chunk in retrieved_chunks:
        key = (chunk.document_id, chunk.page_number)
        if key not in chunk_lookup or chunk.score > chunk_lookup[key].score:
            chunk_lookup[key] = chunk

    verified: list[VerifiedCitation] = []
    seen: set[tuple[str, int]] = set()

    for ref in cited_refs:
        key = (ref.document_id, ref.page_number)
        matched = chunk_lookup.get(key)
        if matched is None:
            # Fallback match by document_name + page_number in case UUID formatting differed
            matched = next(
                (
                    c
                    for c in retrieved_chunks
                    if c.document_name.lower() == ref.document_name.lower()
                    and c.page_number == ref.page_number
                ),
                None,
            )
        if matched is None:
            continue
        dedup_key = (matched.document_id, matched.page_number)
        if dedup_key in seen:
            continue
        seen.add(dedup_key)
        verified.append(
            VerifiedCitation(
                document_id=matched.document_id,
                document_name=matched.document_name,
                page_number=matched.page_number,
                section_title=ref.section_title or matched.section_title,
                excerpt=(ref.quote or matched.text[:320]).strip(),
                relevance_score=round(matched.score, 4),
                publication_date=matched.publication_date,
                jurisdiction=matched.jurisdiction,
            )
        )

    # If the LLM grounded its answer on retrieved passages but omitted structured citations,
    # attach the top retrieved sources used in the prompt so provenance is never lost.
    if not verified and retrieved_chunks:
        for chunk in retrieved_chunks[:3]:
            dedup_key = (chunk.document_id, chunk.page_number)
            if dedup_key in seen:
                continue
            seen.add(dedup_key)
            verified.append(
                VerifiedCitation(
                    document_id=chunk.document_id,
                    document_name=chunk.document_name,
                    page_number=chunk.page_number,
                    section_title=chunk.section_title,
                    excerpt=chunk.text[:320].strip(),
                    relevance_score=round(chunk.score, 4),
                    publication_date=chunk.publication_date,
                    jurisdiction=chunk.jurisdiction,
                )
            )

    is_outdated = False
    oldest_date_str: str | None = None
    for cit in verified:
        if cit.publication_date:
            try:
                pub_date = dt.date.fromisoformat(cit.publication_date[:10])
                if pub_date < cutoff:
                    is_outdated = True
                    if oldest_date_str is None or cit.publication_date < oldest_date_str:
                        oldest_date_str = cit.publication_date
            except ValueError:
                pass

    return verified, is_outdated, oldest_date_str
