import re

FINANCIAL_SYNONYMS = {
    "operating profit": ["operating income", "EBIT"],
    "net profit": ["profit after tax", "PAT"],
    "revenue": ["sales", "turnover"],
    "net sales": ["revenue", "sales"],
    "profit before tax": ["PBT", "earnings before tax"],
    "earnings per share": ["EPS"],
    "cash flow": ["operating cash flow", "cash generated from operations"],
    "debt": ["borrowings", "total debt"],
    "return on equity": ["ROE"],
    "return on capital employed": ["ROCE"],
}

def rewrite_query(query):
    """
    Expand a financial search query with relevant synonyms.
    Preserve the original query and avoid duplicate terms.
    """
    if not query or not query.strip():
        raise ValueError("Search query cannot be empty.")

    original_query = re.sub(r"\s+", " ", query).strip()
    query_lower = original_query.lower()

    additions = []

    for term, synonyms in FINANCIAL_SYNONYMS.items():
        pattern = rf"\b{re.escape(term)}\b"

        if re.search(pattern, query_lower):
            additions.extend(synonyms)

    unique_additions = []
    for synonym in additions:
        if synonym.lower() not in query_lower:
            if synonym.lower() not in [
                item.lower() for item in unique_additions
            ]:
                unique_additions.append(synonym)

    if not unique_additions:
        return original_query

    return f"{original_query} {' '.join(unique_additions)}"
