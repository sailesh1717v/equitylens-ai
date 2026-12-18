import re

EXPECTED_FIELDS = {
    "business_overview",
    "products_services",
    "business_segments",
    "competitive_advantages",
    "business_risks",
    "revenue_sources",
}

def normalize_text(text):
    """Normalize whitespace and case for evidence comparison."""

    return re.sub(r"\s+", " ", text).strip().casefold()

def validate_business_evidence(evidence_records, retrieved_documents):
    """
    Verify extracted evidence against retrieved document chunks.

    Each evidence record must contain:
        field
        claim
        quote
        document_name
        page_number

    A record is verified only if its quoted text appears
    in the matching retrieved document and page.
    """

    if not isinstance(evidence_records, list):
        raise TypeError("Evidence records must be a list.")

    if not isinstance(retrieved_documents, list):
        raise TypeError("Retrieved documents must be a list.")

    verified = []
    rejected = []

    document_lookup = {}

    for document in retrieved_documents:
        metadata = document.get("metadata", {})

        key = (
            metadata.get("document_name"),
            metadata.get("page_number"),
        )

        document_lookup.setdefault(key, []).append(
            normalize_text(document.get("text", ""))
        )

    for record in evidence_records:

        if not isinstance(record, dict):
            rejected.append({
                "record": record,
                "reason": "Evidence record must be a dictionary.",
            })
            continue

        field = record.get("field")
        claim = record.get("claim")
        quote = record.get("quote")
        document_name = record.get("document_name")
        page_number = record.get("page_number")

        if field not in EXPECTED_FIELDS:
            reason = "Unknown business intelligence field."
        elif not isinstance(claim, str) or not claim.strip():
            reason = "Claim is missing or invalid."
        elif not isinstance(quote, str) or not quote.strip():
            reason = "Supporting quotation is missing."
        elif not document_name or page_number is None:
            reason = "Source document or page number is missing."
        else:
            matching_documents = document_lookup.get(
                (document_name, page_number),
                [],
            )

            normalized_quote = normalize_text(quote)

            if not matching_documents:
                reason = "Referenced document page was not retrieved."
            elif not any(
                normalized_quote in text
                for text in matching_documents
            ):
                reason = "Quoted evidence was not found on the cited page."
            else:
                verified.append({
                    "field": field,
                    "claim": claim.strip(),
                    "evidence": quote.strip(),
                    "document_name": document_name,
                    "page_number": page_number,
                    "verification_status": "verified",
                })
                continue

        rejected.append({
            "record": record,
            "reason": reason,
        })

    return {
        "verified": verified,
        "rejected": rejected,
        "verified_count": len(verified),
        "rejected_count": len(rejected),
    }
