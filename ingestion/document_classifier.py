
import re


DOCUMENT_PATTERNS = {
    "annual_report": [
        r"\bannual report\b",
        r"\bintegrated annual report\b",
    ],
    "quarterly_results": [
        r"\bquarterly results\b",
        r"\bunaudited financial results\b",
        r"\bfinancial results for the quarter\b",
        r"\bresults for the quarter\b",
    ],
    "investor_presentation": [
        r"\binvestor presentation\b",
        r"\binvestor update\b",
        r"\bearnings presentation\b",
    ],
    "financial_analysis": [
        r"\bratio analysis\b",
        r"\bfinancial ratio analysis\b",
        r"\bfinancial performance\b",
    ],
    "financial_report": [
        r"\bsample financial document\b",
        r"\bfinancial report\b",
        r"\bfinancial summary\b",
        r"\bfinancial statements\b",
    ],
}


def classify_document(pages):
    """
    Classify a financial document using its opening page first,
    then use the full document as a fallback.
    """

    if not pages:
        return "unknown"

    first_page_text = pages[0].get("text", "").lower()
    full_text = " ".join(
        page.get("text", "") for page in pages
    ).lower()

    first_page_text = re.sub(r"\s+", " ", first_page_text)
    full_text = re.sub(r"\s+", " ", full_text)

    for document_type, patterns in DOCUMENT_PATTERNS.items():
        for pattern in patterns:
            if re.search(pattern, first_page_text):
                return document_type

    scores = {}

    for document_type, patterns in DOCUMENT_PATTERNS.items():
        scores[document_type] = sum(
            len(re.findall(pattern, full_text))
            for pattern in patterns
        )

    best_type = max(scores, key=scores.get)

    if scores[best_type] == 0:
        return "unknown"

    return best_type
