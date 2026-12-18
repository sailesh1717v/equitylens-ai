import json
from retrieval.hybrid_retriever import hybrid_search
from generation.business_intelligence_extractor import extract_business_intelligence
from intelligence.business_intelligence_parser import parse_business_intelligence
from intelligence.evidence_validator import validate_business_evidence

BUSINESS_RESEARCH_QUERIES = {
    "business_overview": (
        "Describe the company's business, operations, "
        "business model and principal activities."
    ),
    "products_services": (
        "What products and services does the company offer?"
    ),
    "business_segments": (
        "What are the company's operating and reportable "
        "business segments?"
    ),
    "competitive_advantages": (
        "What competitive advantages, strengths and "
        "market positioning does the company disclose?"
    ),
    "business_risks": (
        "What principal business risks and risk factors "
        "does the company disclose?"
    ),
    "revenue_sources": (
        "What are the company's revenue sources and "
        "how is revenue generated?"
    ),
}

def _deduplicate_documents(documents):
    unique_documents = []
    seen = set()

    for document in documents:
        metadata = document.get("metadata", {})
        text = document.get("text", "").strip()

        if not text:
            continue

        key = (
            metadata.get("document_name"),
            metadata.get("page_number"),
            text,
        )

        if key not in seen:
            seen.add(key)
            unique_documents.append(document)

    return unique_documents

def research_company_business(
    company,
    financial_year=None,
    top_k=5,
):
    if not isinstance(company, str) or not company.strip():
        raise ValueError("Company cannot be empty.")

    if (
        not isinstance(top_k, int)
        or isinstance(top_k, bool)
        or top_k <= 0
    ):
        raise ValueError("top_k must be a positive integer.")

    all_documents = []

    for query in BUSINESS_RESEARCH_QUERIES.values():
        retrieved_documents = hybrid_search(
            query,
            top_k=top_k,
            company=company,
            financial_year=financial_year,
        )

        all_documents.extend(retrieved_documents)

    unique_documents = _deduplicate_documents(all_documents)

    if not unique_documents:
        return {
            "status": "insufficient_evidence",
            "company": company,
            "financial_year": financial_year,
            "business_intelligence": None,
            "evidence_validation": None,
            "sources": [],
            "retrieved_document_count": 0,
        }

    extraction = extract_business_intelligence(unique_documents)

    if extraction.get("status") != "success":
        return {
            "status": "insufficient_evidence",
            "company": company,
            "financial_year": financial_year,
            "business_intelligence": None,
            "evidence_validation": None,
            "sources": [],
            "retrieved_document_count": len(unique_documents),
            "message": extraction.get("message"),
        }

    try:
        extracted_data = json.loads(
            extraction["business_intelligence"]
        )
    except (json.JSONDecodeError, TypeError) as error:
        raise ValueError(
            "Business intelligence extraction returned invalid JSON."
        ) from error

    if not isinstance(extracted_data, dict):
        raise ValueError(
            "Business intelligence response must be a JSON object."
        )

    evidence_records = extracted_data.pop(
        "evidence_records",
        [],
    )

    if not isinstance(evidence_records, list):
        raise ValueError(
            "Evidence records must be a list."
        )

    validation = validate_business_evidence(
        evidence_records,
        unique_documents,
    )

    source_list = [
        (
            f"{source['document_name']}, "
            f"page {source['page_number']}"
        )
        for source in extraction["sources"]
    ]

    structured_data = parse_business_intelligence(
        json.dumps(extracted_data),
        sources=source_list,
    )

    return {
        "status": "success",
        "company": company,
        "financial_year": financial_year,
        "business_intelligence": structured_data,
        "evidence_validation": validation,
        "sources": extraction["sources"],
        "retrieved_document_count": len(unique_documents),
    }
