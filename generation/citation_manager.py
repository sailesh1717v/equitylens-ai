import re

def extract_sources(retrieved_documents, question="", answer=""):
    """
    Extract unique source references that directly support
    the financial metric and figure in the answer.
    """

    sources = []
    seen = set()
    question_lower = question.lower()
    answer_lower = answer.lower()
    stop_words = {
        "what", "was", "is", "the", "for", "in", "of",
        "how", "much", "did", "does", "a", "an", "to",
        "and", "with", "on", "from"
    }
    question_terms = {
        word for word in re.findall(r"\b\w+\b", question_lower)
        if word not in stop_words and len(word) > 2
    }
    financial_figures = set(
        re.findall(
            r"(?:₹|INR|Rs\.?)\s*([\d,]+(?:\.\d+)?)"
            r"|([\d,]+(?:\.\d+)?)\s*(?:crore|lakh|million|billion|%)",
            answer_lower
        )
        for _ in []
    )

    figures = set()
    for match in re.finditer(
        r"(?:₹|INR|Rs\.?)\s*([\d,]+(?:\.\d+)?)"
        r"|([\d,]+(?:\.\d+)?)\s*(?:crore|lakh|million|billion|%)",
        answer_lower
    ):
        figure = match.group(1) or match.group(2)
        figures.add(figure.replace(",", ""))

    if not figures:
        figures = {
            number.replace(",", "")
            for number in re.findall(r"\b\d[\d,]*(?:\.\d+)?\b", answer_lower)
            if not (len(number.replace(",", "")) == 4
                    and number.replace(",", "").startswith(("19", "20")))
        }

    for document in retrieved_documents:
        metadata = document.get("metadata", {})
        text = document.get("text", "").lower()

        document_name = metadata.get("document_name")
        page_number = metadata.get("page_number")

        if not document_name or page_number is None or not text:
            continue

        matching_terms = {
            term for term in question_terms if term in text
        }

        normalized_text = re.sub(r"[^\d]", "", text)

        matching_figures = {
            figure for figure in figures
            if figure in normalized_text
        }

        if not matching_terms or not matching_figures:
            continue

        source_key = (document_name, page_number)

        if source_key in seen:
            continue

        seen.add(source_key)

        sources.append({
            "document_name": document_name,
            "page_number": page_number,
            "company": metadata.get("company", "Unknown company"),
            "financial_year": metadata.get(
                "financial_year", "Unknown year"
            )
        })

    return sources

def format_sources(sources):
    """
    Format verified source references for display.
    """

    if not sources:
        return "No verifiable source references available."
    formatted_sources = []

    for source in sources:
        formatted_sources.append(
            f"- {source['document_name']}, "
            f"page {source['page_number']}"
        )

    return "\n".join(formatted_sources)

def extract_business_sources(retrieved_documents):
    """
    Extract unique document references for qualitative
    business intelligence evidence.
    """

    sources = []
    seen = set()

    for document in retrieved_documents:
        metadata = document.get("metadata", {})
        text = document.get("text", "").strip()

        document_name = metadata.get("document_name")
        page_number = metadata.get("page_number")

        if not document_name or page_number is None or not text:
            continue

        source_key = (document_name, page_number)

        if source_key in seen:
            continue

        seen.add(source_key)

        sources.append({
            "document_name": document_name,
            "page_number": page_number,
            "company": metadata.get("company", "Unknown company"),
            "financial_year": metadata.get(
                "financial_year", "Unknown year"
            ),
        })

    return sources
