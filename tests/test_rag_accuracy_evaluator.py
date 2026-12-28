from evaluation.rag_accuracy_evaluator import evaluate_evidence_verification
from intelligence.evidence_validator import validate_business_evidence

def test_all_evidence_verified():
    result = {
        "verified_count": 8,
        "rejected_count": 0,
    }

    evaluation = evaluate_evidence_verification(result)

    assert evaluation["verification_rate"] == 100.0
    assert evaluation["rejection_rate"] == 0.0
    assert evaluation["evaluation_status"] == "completed"

def test_partial_evidence_verified():
    result = {
        "verified_count": 7,
        "rejected_count": 3,
    }

    evaluation = evaluate_evidence_verification(result)

    assert evaluation["verification_rate"] == 70.0
    assert evaluation["rejection_rate"] == 30.0

def test_all_evidence_rejected():
    result = {
        "verified_count": 0,
        "rejected_count": 5,
    }

    evaluation = evaluate_evidence_verification(result)

    assert evaluation["verification_rate"] == 0.0
    assert evaluation["rejection_rate"] == 100.0

def test_no_evidence():
    result = {
        "verified_count": 0,
        "rejected_count": 0,
    }

    evaluation = evaluate_evidence_verification(result)

    assert evaluation["total_evidence"] == 0
    assert evaluation["evaluation_status"] == "no_evidence"

def test_missing_counts():
    evaluation = evaluate_evidence_verification({})

    assert evaluation["verification_rate"] == 0.0
    assert evaluation["evaluation_status"] == "no_evidence"

def test_evaluator_with_actual_validator_output():
    result = validate_business_evidence(
        [
            {
                "field": "business_overview",
                "claim": "Company overview",
                "quote": "The company provides IT services.",
                "document_name": "report.pdf",
                "page_number": 1,
            }
        ],
        [
            {
                "text": "The company provides IT services.",
                "metadata": {
                    "document_name": "report.pdf",
                    "page_number": 1,
                },
            }
        ],
    )

    evaluation = evaluate_evidence_verification(result)

    assert evaluation["total_evidence"] == 1
    assert evaluation["verification_rate"] == 100.0