from dataclasses import dataclass
from typing import Sequence


@dataclass
class EvalQuestionResult:
    question_id: str
    language: str
    expected_answerable: bool
    is_grounded: bool
    response_language: str
    precision_at_k: float
    reciprocal_rank: float
    citation_accurate: bool
    refusal_correct: bool
    faithfulness_score: float


def compute_precision_at_k(
    retrieved_doc_names: Sequence[str],
    expected_doc_names: Sequence[str],
    k: int = 3,
) -> float:
    """Compute Precision@k over unique retrieved document names in top-k slots."""
    if not expected_doc_names:
        return 1.0 if not retrieved_doc_names else 0.0
    top_k = list(retrieved_doc_names)[:k]
    if not top_k:
        return 0.0
    expected_set = {name.lower() for name in expected_doc_names}
    hits = sum(1 for name in top_k if name.lower() in expected_set)
    return hits / len(top_k)


def compute_reciprocal_rank(
    retrieved_doc_names: Sequence[str],
    expected_doc_names: Sequence[str],
) -> float:
    """Compute Reciprocal Rank of the first relevant document."""
    if not expected_doc_names:
        return 1.0 if not retrieved_doc_names else 0.0
    expected_set = {name.lower() for name in expected_doc_names}
    for idx, name in enumerate(retrieved_doc_names, start=1):
        if name.lower() in expected_set:
            return 1.0 / idx
    return 0.0


def compute_citation_accuracy(
    cited_pairs: Sequence[tuple[str, int]],
    expected_doc_names: Sequence[str],
    expected_pages: Sequence[int],
) -> bool:
    """Return True if at least one verified citation matches the expected document and page."""
    if not expected_doc_names:
        return len(cited_pairs) == 0
    expected_docs = {d.lower() for d in expected_doc_names}
    expected_page_set = set(expected_pages)
    for doc_name, page_num in cited_pairs:
        if doc_name.lower() in expected_docs and (not expected_page_set or page_num in expected_page_set):
            return True
    return False


def compute_faithfulness_score(
    answer_text: str,
    official_facts: str | None,
    expected_keywords: Sequence[str],
) -> float:
    """Measure presence of documented factual anchors in the grounded output."""
    if not expected_keywords:
        return 1.0
    combined = f"{answer_text} {official_facts or ''}".lower()
    matched = sum(1 for kw in expected_keywords if kw.lower() in combined)
    return matched / len(expected_keywords)


def summarize_evaluation(results: Sequence[EvalQuestionResult]) -> dict:
    """Aggregate retrieval, citation, hallucination-refusal, and per-language metrics."""
    answerable = [r for r in results if r.expected_answerable]
    traps = [r for r in results if not r.expected_answerable]

    def _avg(vals: list[float]) -> float:
        return round(sum(vals) / len(vals), 4) if vals else 0.0

    by_lang: dict[str, dict] = {}
    for lang in ("en", "hi", "te"):
        lang_all = [r for r in results if r.language == lang]
        lang_ans = [r for r in lang_all if r.expected_answerable]
        lang_traps = [r for r in lang_all if not r.expected_answerable]
        by_lang[lang] = {
            "count": len(lang_all),
            "precision_at_k": _avg([r.precision_at_k for r in lang_ans]),
            "mrr": _avg([r.reciprocal_rank for r in lang_ans]),
            "citation_accuracy": _avg([1.0 if r.citation_accurate else 0.0 for r in lang_ans]),
            "faithfulness": _avg([r.faithfulness_score for r in lang_ans]),
            "language_match_rate": _avg([1.0 if r.response_language == r.language else 0.0 for r in lang_all]),
            "hallucination_refusal_rate": _avg([1.0 if r.refusal_correct else 0.0 for r in lang_traps]),
        }

    return {
        "total_questions": len(results),
        "answerable_questions": len(answerable),
        "hallucination_traps": len(traps),
        "precision_at_k": _avg([r.precision_at_k for r in answerable]),
        "mrr": _avg([r.reciprocal_rank for r in answerable]),
        "citation_accuracy": _avg([1.0 if r.citation_accurate else 0.0 for r in answerable]),
        "answer_faithfulness": _avg([r.faithfulness_score for r in answerable]),
        "hallucination_refusal_rate": _avg([1.0 if r.refusal_correct else 0.0 for r in traps]),
        "language_match_rate": _avg([1.0 if r.response_language == r.language else 0.0 for r in results]),
        "metrics_by_language": by_lang,
    }
