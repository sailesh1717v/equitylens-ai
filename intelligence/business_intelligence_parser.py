import json
from intelligence.business_intelligence import build_business_intelligence

EXPECTED_FIELDS = [
    "business_overview",
    "products_services",
    "business_segments",
    "competitive_advantages",
    "business_risks",
    "revenue_sources",
]

def parse_business_intelligence(response, sources=None):
    """
    Convert an LLM JSON response into validated
    business intelligence fields.
    """

    if not isinstance(response, str) or not response.strip():
        raise ValueError("Response cannot be empty.")
    try:
        data = json.loads(response)
    except json.JSONDecodeError as error:
        raise ValueError(
            "LLM response must contain valid JSON."
        ) from error
    if not isinstance(data, dict):
        raise ValueError("LLM response must be a JSON object.")

    missing_fields = [
        field for field in EXPECTED_FIELDS
        if field not in data
    ]
    if missing_fields:
        raise ValueError(
            f"Missing required fields: {missing_fields}"
        )

    return build_business_intelligence(
        business_overview=data["business_overview"],
        products_services=data["products_services"],
        business_segments=data["business_segments"],
        competitive_advantages=data["competitive_advantages"],
        business_risks=data["business_risks"],
        revenue_sources=data["revenue_sources"],
        source_documents=sources,
    )
