from intelligence.evidence_validator import validate_business_evidence

DOCUMENTS = [
    {
        "text": (
            "The company provides software development "
            "and cloud migration services."
        ),
        "metadata": {
            "document_name": "annual_report.pdf",
            "page_number": 5,
        },
    }
]

def test_valid_evidence():
    records = [
        {
            "field": "business_overview",
            "claim": "The company provides software services.",
            "quote": "The company provides software development",
            "document_name": "annual_report.pdf",
            "page_number": 5,
        }
    ]

    result = validate_business_evidence(records, DOCUMENTS)

    assert result["verified_count"] == 1
    assert result["rejected_count"] == 0

def test_invalid_quotation():
    records = [
        {
            "field": "business_overview",
            "claim": "The company provides banking services.",
            "quote": "The company provides banking services.",
            "document_name": "annual_report.pdf",
            "page_number": 5,
        }
    ]

    result = validate_business_evidence(records, DOCUMENTS)

    assert result["verified_count"] == 0
    assert result["rejected_count"] == 1

def test_wrong_page_number():
    records = [
        {
            "field": "business_overview",
            "claim": "The company provides software services.",
            "quote": "The company provides software development",
            "document_name": "annual_report.pdf",
            "page_number": 10,
        }
    ]

    result = validate_business_evidence(records, DOCUMENTS)

    assert result["rejected_count"] == 1

def test_unknown_field():
    records = [
        {
            "field": "company_recommendation",
            "claim": "Buy the company.",
            "quote": "The company provides software development",
            "document_name": "annual_report.pdf",
            "page_number": 5,
        }
    ]

    result = validate_business_evidence(records, DOCUMENTS)

    assert result["rejected_count"] == 1

def test_missing_evidence():
    result = validate_business_evidence([], DOCUMENTS)

    assert result["verified_count"] == 0
    assert result["rejected_count"] == 0

def test_whitespace_and_case_normalization():
    records = [
        {
            "field": "business_overview",
            "claim": "Software services provider.",
            "quote": "THE COMPANY   PROVIDES software development",
            "document_name": "annual_report.pdf",
            "page_number": 5,
        }
    ]

    result = validate_business_evidence(records, DOCUMENTS)

    assert result["verified_count"] == 1

def test_invalid_input_type():
    import pytest

    with pytest.raises(TypeError):
        validate_business_evidence("invalid", DOCUMENTS)
