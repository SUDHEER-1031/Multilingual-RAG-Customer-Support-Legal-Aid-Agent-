import re
from typing import Literal

SupportedLanguage = Literal["en", "hi", "te"]

_TELUGU_RE = re.compile(r"[\u0C00-\u0C7F]")
_DEVANAGARI_RE = re.compile(r"[\u0900-\u097F]")

# Strong multi-word Romanized cues only when user types Tenglish / Hinglish
_ROMAN_TE_CUES = ("cheppandi", "gurinchi", "ela apply", "kavali", "raithulaku", "pathakam")
_ROMAN_HI_CUES = ("kya hai", "kaise kare", "bataiye", "yojana ke", "kanooni sahayata", "patrata")


def detect_language(text: str) -> SupportedLanguage:
    """Detect Telugu, Hindi, or English from Unicode script blocks and strong transliterated cues."""
    if not text:
        return "en"
    if _TELUGU_RE.search(text):
        return "te"
    if _DEVANAGARI_RE.search(text):
        return "hi"

    lowered = text.lower()
    if any(cue in lowered for cue in _ROMAN_TE_CUES):
        return "te"
    if any(cue in lowered for cue in _ROMAN_HI_CUES):
        return "hi"
    return "en"


def resolve_target_language(text: str, preferred_language: str | None = None) -> tuple[SupportedLanguage, SupportedLanguage]:
    """
    Return (detected_query_language, target_response_language).
    When preferred_language is None or 'auto', the response matches the question language.
    """
    detected = detect_language(text)
    if preferred_language in ("en", "hi", "te"):
        return detected, preferred_language  # type: ignore[return-value]
    return detected, detected


LANGUAGE_NAMES: dict[SupportedLanguage, str] = {
    "en": "English",
    "hi": "Hindi (हिन्दी, Devanagari script)",
    "te": "Telugu (తెలుగు, Telugu script)",
}


def missing_evidence_message(lang: SupportedLanguage) -> str:
    messages: dict[SupportedLanguage, str] = {
        "en": (
            "This could not be verified from the uploaded official documents. "
            "No sufficiently relevant passages were found in the indexed corpus. "
            "Please upload the relevant official government notification or check an official government portal."
        ),
        "hi": (
            "अपलोड किए गए आधिकारिक दस्तावेजों से इसकी पुष्टि नहीं की जा सकी। "
            "इंडेक्स किए गए दस्तावेजों में इस प्रश्न से संबंधित पर्याप्त विश्वसनीय जानकारी उपलब्ध नहीं है। "
            "कृपया संबंधित आधिकारिक सरकारी अधिसूचना अपलोड करें या आधिकारिक सरकारी पोर्टल देखें।"
        ),
        "te": (
            "అప్‌లోడ్ చేసిన అధికారిక పత్రాల ఆధారంగా ఈ సమాచారాన్ని ధృవీకరించలేకపోయాము. "
            "ఇండెక్స్ చేసిన పత్రాలలో ఈ ప్రశ్నకు సంబంధించిన తగిన ఆధారాలు లభించలేదు. "
            "దయచేసి సంబంధిత అధికారిక ప్రభుత్వ నోటిఫికేషన్‌ను అప్‌లోడ్ చేయండి లేదా అధికారిక పోర్టల్‌ను పరిశీలించండి."
        ),
    }
    return messages[lang]


def legal_disclaimer(lang: SupportedLanguage) -> str:
    messages: dict[SupportedLanguage, str] = {
        "en": (
            "Legal Information Disclaimer: This response provides general legal information grounded in "
            "uploaded reference documents and does NOT constitute personalized legal advice. For individual "
            "cases, please consult a qualified advocate or contact NALSA (Helpline 15100) / your State or "
            "District Legal Services Authority (SLSA/DLSA)."
        ),
        "hi": (
            "कानूनी जानकारी अस्वीकरण: यह उत्तर अपलोड किए गए संदर्भ दस्तावेजों पर आधारित सामान्य कानूनी जानकारी "
            "प्रदान करता है, यह व्यक्तिगत कानूनी सलाह नहीं है। किसी व्यक्तिगत मामले के लिए कृपया योग्य अधिवक्ता "
            "या NALSA (हेल्पलाइन 15100) / राज्य या जिला विधिक सेवा प्राधिकरण (SLSA/DLSA) से संपर्क करें।"
        ),
        "te": (
            "న్యాయ సమాచార గమనిక: ఈ సమాధానం అప్‌లోడ్ చేసిన పత్రాల ఆధారంగా సాధారణ చట్టపరమైన సమాచారాన్ని మాత్రమే "
            "అందిస్తుంది, ఇది వ్యక్తిగత న్యాయ సలహా కాదు. వ్యక్తిగత కేసుల కోసం అర్హత కలిగిన న్యాయవాదిని లేదా "
            "NALSA (హెల్ప్‌లైన్ 15100) / మీ రాష్ట్ర లేదా జిల్లా న్యాయ సేవా అధికారి సంస్థ (SLSA/DLSA)ను సంప్రదించండి."
        ),
    }
    return messages[lang]


def outdated_warning_note(lang: SupportedLanguage, oldest_date: str | None) -> str:
    date_part = f" ({oldest_date})" if oldest_date else ""
    messages: dict[SupportedLanguage, str] = {
        "en": f"Notice: One or more cited source documents{date_part} may be outdated. Verify current circulars before acting.",
        "hi": f"सूचना: संदर्भित एक या अधिक आधिकारिक दस्तावेज़{date_part} पुराने हो सकते हैं। कार्रवाई से पहले नवीनतम परिपत्र जांचें।",
        "te": f"గమనిక: పేర్కొన్న అధికారిక పత్రాలలో ఒకటి లేదా అంతకంటే ఎక్కువ{date_part} పాతవి కావచ్చు. చర్య తీసుకునే ముందు తాజా నోటిఫికేషన్లను సరిచూడండి.",
    }
    return messages[lang]
