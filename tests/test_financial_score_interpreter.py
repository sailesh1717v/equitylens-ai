import pytest
from analysis.financial_score_interpreter import (
    interpret_financial_score,
)

def create_score_data():
    return {
        "overall_score": 86,
        "data_coverage_pct": 100,
        "strengths": ["Profitability", "Returns"],
        "weaknesses": ["Growth"],
    }

def test_strong_score_interpretation():
    result = interpret_financial_score(create_score_data())

    assert result["classification"] == "Strong"

def test_good_score_interpretation():
    data = create_score_data()
    data["overall_score"] = 70

    result = interpret_financial_score(data)

    assert result["classification"] == "Good"

def test_moderate_score_interpretation():
    data = create_score_data()
    data["overall_score"] = 55

    result = interpret_financial_score(data)

    assert result["classification"] == "Moderate"

def test_weak_score_interpretation():
    data = create_score_data()
    data["overall_score"] = 35

    result = interpret_financial_score(data)

    assert result["classification"] == "Weak"

def test_low_coverage_warning():
    data = create_score_data()
    data["data_coverage_pct"] = 30

    result = interpret_financial_score(data)

    assert result["coverage_warning"] is not None
    assert result["coverage_assessment"] == "Low data coverage."

def test_high_coverage_has_no_warning():
    result = interpret_financial_score(create_score_data())

    assert result["coverage_warning"] is None

def test_strengths_and_weaknesses_are_preserved():
    result = interpret_financial_score(create_score_data())

    assert result["strengths"] == ["Profitability", "Returns"]
    assert result["weaknesses"] == ["Growth"]

def test_invalid_input_raises_type_error():
    with pytest.raises(TypeError):
        interpret_financial_score("invalid")

def test_missing_score_raises_value_error():
    data = create_score_data()
    data.pop("overall_score")

    with pytest.raises(ValueError):
        interpret_financial_score(data)

def test_score_out_of_range_raises_error():
    data = create_score_data()
    data["overall_score"] = 120

    with pytest.raises(ValueError):
        interpret_financial_score(data)
