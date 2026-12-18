from datetime import datetime

def _validate_list(value, field_name):
    if value is None:
        return

    if not isinstance(value, list):
        raise TypeError(f"{field_name} must be a list.")

    if not all(isinstance(item, str) for item in value):
        raise TypeError(f"All items in {field_name} must be strings.")

def build_business_intelligence(
    business_overview=None,
    products_services=None,
    business_segments=None,
    competitive_advantages=None,
    business_risks=None,
    revenue_sources=None,
    source_documents=None,
):
    """
    Build a structured business intelligence profile.

    Information should be extracted from reliable company
    documents or verified sources.

    Missing information remains empty rather than being invented.
    """

    _validate_list(products_services, "products_services")
    _validate_list(business_segments, "business_segments")
    _validate_list(competitive_advantages, "competitive_advantages")
    _validate_list(business_risks, "business_risks")
    _validate_list(revenue_sources, "revenue_sources")
    _validate_list(source_documents, "source_documents")

    if business_overview is not None:
        if not isinstance(business_overview, str):
            raise TypeError("business_overview must be a string.")

    return {
        "business_overview": business_overview or None,

        "products_services": products_services or [],

        "business_segments": business_segments or [],

        "competitive_advantages": competitive_advantages or [],

        "business_risks": business_risks or [],

        "revenue_sources": revenue_sources or [],

        "source_documents": source_documents or [],

        "research_metadata": {
            "generated_at": datetime.now().isoformat(),
            "status": "structured",
        },
    }
