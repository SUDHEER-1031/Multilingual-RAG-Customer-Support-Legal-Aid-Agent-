from typing import Any

from app.db.models import Scheme
from app.schemas.scheme import CriterionMatchResult, EligibilityCheckResponse
from app.services.rag.language import SupportedLanguage

ELIGIBILITY_NOTICES: dict[SupportedLanguage, str] = {
    "en": (
        "Preliminary Check Only: This comparison is based solely on documented criteria in the uploaded "
        "official PDF and is NEVER an official eligibility confirmation. Apply and verify directly via the "
        "official government portal or designated department officer."
    ),
    "hi": (
        "केवल प्रारंभिक जांच: यह तुलना केवल अपलोड किए गए आधिकारिक PDF में दर्ज मानदंडों पर आधारित है और "
        "यह कभी भी आधिकारिक पात्रता पुष्टि नहीं है। कृपया आधिकारिक सरकारी पोर्टल या संबंधित विभाग से सत्यापन कराएं।"
    ),
    "te": (
        "ప్రాథమిక తనిఖీ మాత్రమే: ఈ పోలిక అప్‌లోడ్ చేసిన అధికారిక PDF లోని నిబంధనలపై మాత్రమే ఆధారపడి ఉంటుంది; "
        "ఇది అధికారిక అర్హత నిర్ధారణ కాదు. దయచేసి అధికారిక ప్రభుత్వ పోర్టల్ లేదా సంబంధిత అధికారి వద్ద ధృవీకరించుకోండి."
    ),
}


def evaluate_scheme_eligibility(
    scheme: Scheme,
    user_answers: dict[str, Any],
    language: SupportedLanguage = "en",
) -> EligibilityCheckResponse:
    """
    Compare user responses against documented scheme eligibility rules.
    Never claims official approval.
    """
    results: list[CriterionMatchResult] = []
    all_matched = True

    criteria = scheme.eligibility_criteria or []
    if not criteria:
        return EligibilityCheckResponse(
            scheme_id=scheme.id,
            scheme_name=scheme.name,
            preliminary_match=False,
            matched_criteria=[],
            notice=ELIGIBILITY_NOTICES[language],
            source_pages=list(scheme.source_pages or []),
            document_id=scheme.document_id,
        )

    for item in criteria:
        key = str(item.get("key", ""))
        label = str(item.get("expected_rule") or item.get("question") or key)
        field_type = item.get("field_type", "boolean")
        ans = user_answers.get(key)

        if ans is None or ans == "":
            all_matched = False
            results.append(
                CriterionMatchResult(
                    key=key,
                    label=label,
                    status="uncertain",
                    note="Not answered; verify against documented rule.",
                )
            )
            continue

        if field_type == "boolean":
            expected = bool(item.get("required_value", True))
            actual = ans if isinstance(ans, bool) else str(ans).strip().lower() in ("true", "yes", "1", "y")
            matched = actual == expected
            if not matched:
                all_matched = False
            results.append(
                CriterionMatchResult(
                    key=key,
                    label=label,
                    status="matched" if matched else "unmatched",
                    note=f"Documented rule: {label}",
                )
            )
        elif field_type == "number":
            try:
                num = float(ans)
            except (TypeError, ValueError):
                all_matched = False
                results.append(
                    CriterionMatchResult(
                        key=key,
                        label=label,
                        status="uncertain",
                        note="Invalid numeric input.",
                    )
                )
                continue

            min_val = item.get("min_value")
            max_val = item.get("max_value")
            matched = True
            if min_val is not None and num < float(min_val):
                matched = False
            if max_val is not None and num > float(max_val):
                matched = False
            if not matched:
                all_matched = False
            results.append(
                CriterionMatchResult(
                    key=key,
                    label=label,
                    status="matched" if matched else "unmatched",
                    note=f"Provided value {num} compared against documented rule: {label}",
                )
            )
        else:
            req_val = item.get("required_value")
            if req_val is None:
                results.append(
                    CriterionMatchResult(
                        key=key,
                        label=label,
                        status="uncertain",
                        note=f"Recorded response '{ans}'; review manually against: {label}",
                    )
                )
                all_matched = False
            else:
                matched = str(ans).strip().lower() == str(req_val).strip().lower()
                if not matched:
                    all_matched = False
                results.append(
                    CriterionMatchResult(
                        key=key,
                        label=label,
                        status="matched" if matched else "unmatched",
                        note=f"Documented rule: {label}",
                    )
                )

    return EligibilityCheckResponse(
        scheme_id=scheme.id,
        scheme_name=scheme.name,
        preliminary_match=all_matched and len(results) > 0,
        matched_criteria=results,
        notice=ELIGIBILITY_NOTICES[language],
        source_pages=list(scheme.source_pages or []),
        document_id=scheme.document_id,
    )
