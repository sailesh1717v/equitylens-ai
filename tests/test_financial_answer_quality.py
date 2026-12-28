from evaluation.financial_answer_quality import calculate_financial_answer_quality

def test_high_quality_answer():
    result = calculate_financial_answer_quality(
        {"groundedness_rate": 100.0, "unsupported_claims": 0},
        {"verification_rate": 100.0},
    )
    assert result["reliability_score"] == 100.0
    assert result["quality_status"] == "high"

def test_answer_needs_review():
    result = calculate_financial_answer_quality(
        {"groundedness_rate": 90.0, "unsupported_claims": 2},
        {"verification_rate": 95.0},
    )
    assert result["quality_status"] == "needs_review"

def test_moderate_quality_answer():
    result = calculate_financial_answer_quality(
        {"groundedness_rate": 75.0, "unsupported_claims": 0},
        {"verification_rate": 70.0},
    )
    assert result["quality_status"] == "moderate"

def test_low_quality_answer():
    result = calculate_financial_answer_quality(
        {"groundedness_rate": 40.0, "unsupported_claims": 0},
        {"verification_rate": 50.0},
    )
    assert result["quality_status"] == "low"

def test_missing_metrics():
    result = calculate_financial_answer_quality({}, {})
    assert result["reliability_score"] == 0.0
    assert result["quality_status"] == "low"