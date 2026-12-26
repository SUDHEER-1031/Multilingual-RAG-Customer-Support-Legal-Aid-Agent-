from app.eval.metrics import (
    compute_citation_accuracy,
    compute_precision_at_k,
    compute_reciprocal_rank,
)
from app.eval.runner import run_evaluation


def test_retrieval_metric_functions():
    assert compute_precision_at_k(["a.pdf", "b.pdf", "c.pdf"], ["a.pdf", "c.pdf"], k=3) == 2 / 3
    assert compute_reciprocal_rank(["x.pdf", "a.pdf"], ["a.pdf"]) == 0.5
    assert compute_citation_accuracy([("a.pdf", 2)], ["a.pdf"], [1, 2]) is True
    assert compute_citation_accuracy([("a.pdf", 9)], ["a.pdf"], [1, 2]) is False


def test_multilingual_rag_evaluation_benchmark():
    summary = run_evaluation(mode="offline", k=3)
    assert summary["total_questions"] == 13
    assert summary["answerable_questions"] == 10
    assert summary["hallucination_traps"] == 3
    assert summary["precision_at_k"] >= 0.7
    assert summary["mrr"] >= 0.9
    assert summary["citation_accuracy"] >= 0.9
    assert summary["hallucination_refusal_rate"] == 1.0
    assert summary["language_match_rate"] == 1.0
    for lang in ("en", "hi", "te"):
        assert summary["metrics_by_language"][lang]["count"] >= 3
        assert summary["metrics_by_language"][lang]["hallucination_refusal_rate"] == 1.0
