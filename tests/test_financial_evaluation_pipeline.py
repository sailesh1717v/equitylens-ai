from evaluation.financial_evaluation_pipeline import evaluate_financial_answer

def test_pipeline_with_valid_evidence():
    answer = "The company provides IT services."
    evidence_records = [
        {
            "field": "business_overview",
            "claim": "The company provides IT services.",
            "quote": "The company provides IT services.",
            "document_name": "report.pdf",
            "page_number": 1,
        }
    ]
    retrieved_documents = [
        {
            "text": "The company provides IT services.",
            "metadata": {
                "document_name": "report.pdf",
                "page_number": 1,
            },
        }
    ]

    result = evaluate_financial_answer(
        answer,
        evidence_records,
        retrieved_documents,
    )

    assert result["evidence_evaluation"]["verification_rate"] == 100.0
    assert result["groundedness_evaluation"]["groundedness_rate"] == 100.0
    assert result["quality_evaluation"]["quality_status"] == "high"

def test_pipeline_with_unsupported_claim():
    answer = "The company provides IT services. It plans global expansion."
    evidence_records = [
        {
            "field": "business_overview",
            "claim": "The company provides IT services.",
            "quote": "The company provides IT services.",
            "document_name": "report.pdf",
            "page_number": 1,
        }
    ]
    retrieved_documents = [
        {
            "text": "The company provides IT services.",
            "metadata": {
                "document_name": "report.pdf",
                "page_number": 1,
            },
        }
    ]

    result = evaluate_financial_answer(
        answer,
        evidence_records,
        retrieved_documents,
    )

    assert result["groundedness_evaluation"]["unsupported_claims"] == 1
    assert result["quality_evaluation"]["quality_status"] == "needs_review"