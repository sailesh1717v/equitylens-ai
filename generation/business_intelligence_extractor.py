
from generation.llm_client import generate_response
from generation.context_builder import build_context
from generation.citation_manager import extract_business_sources,format_sources


BUSINESS_INTELLIGENCE_SYSTEM_PROMPT = """
You are a financial research analyst.

Extract company business intelligence using ONLY
the supplied company document evidence.

Return ONLY one valid JSON object with these exact fields:

{
    "business_overview": "string or null",
    "products_services": [],
    "business_segments": [],
    "competitive_advantages": [],
    "business_risks": [],
    "revenue_sources": [],
    "evidence_records": [
        {
            "field": "business_overview",
            "claim": "Extracted factual claim",
            "quote": "Exact quotation copied from document evidence",
            "document_name": "Exact document name",
            "page_number": 1
        }
    ]
}

Evidence rules:
- Every evidence record must support one extracted claim.
- The field must be one of the six business intelligence fields.
- The quote must be copied verbatim from the supplied document content.
- Do not paraphrase or rewrite the quote.
- Copy document_name and page_number exactly from the source metadata.
- Page number must be an integer.
- Do not create evidence records for unsupported claims.
- If information is unavailable, use null for business_overview
  and empty arrays for list fields.
- Never invent a quotation, page number or document name.
- Do not use outside knowledge.

Extraction rules:
- Every list item must be a string.
- Preserve company terminology.
- Do not include Markdown code fences.
- Do not include explanations outside the JSON.
"""

def extract_business_intelligence(retrieved_documents):

    if not retrieved_documents:
        return {
            "status": "insufficient_evidence",
            "message": "No relevant company documents retrieved.",
            "business_intelligence": None,
            "sources": [],
        }

    context = build_context(retrieved_documents)

    if not context:
        return {
            "status": "insufficient_evidence",
            "message": "Retrieved documents contain no usable text.",
            "business_intelligence": None,
            "sources": [],
        }

    user_prompt = f"""
Extract business intelligence and supporting evidence
from the following company document excerpts.

DOCUMENT EVIDENCE:
{context}
"""

    answer = generate_response(
        system_prompt=BUSINESS_INTELLIGENCE_SYSTEM_PROMPT,
        user_prompt=user_prompt,
    )

    if not answer or not answer.strip():
        raise RuntimeError("The LLM returned an empty response.")

    if answer.strip().startswith("INSUFFICIENT_EVIDENCE"):
        return {
            "status": "insufficient_evidence",
            "message": answer.strip(),
            "business_intelligence": None,
            "sources": [],
        }

    sources = extract_business_sources(retrieved_documents)

    if not sources:
        return {
            "status": "insufficient_evidence",
            "message": "No verifiable source references were found.",
            "business_intelligence": None,
            "sources": [],
        }

    return {
        "status": "success",
        "business_intelligence": answer.strip(),
        "sources": sources,
        "formatted_sources": format_sources(sources),
    }
