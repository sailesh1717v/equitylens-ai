def interpret_financial_score(score_data):
    """
    Convert financial scoring output into a readable interpretation.

    This interpretation evaluates financial fundamentals only.
    It is not an investment recommendation.
    """

    if not isinstance(score_data, dict):
        raise TypeError("Score data must be a dictionary.")
    score = score_data.get("overall_score")
    coverage = score_data.get("data_coverage_pct")
    if score is None:
        raise ValueError("Overall financial score is missing.")
    if not isinstance(score, (int, float)):
        raise TypeError("Overall score must be numeric.")
    if not 0 <= score <= 100:
        raise ValueError("Overall score must be between 0 and 100.")
    if coverage is None:
        raise ValueError("Data coverage percentage is missing.")
    if not isinstance(coverage, (int, float)):
        raise TypeError("Data coverage must be numeric.")
    if not 0 <= coverage <= 100:
        raise ValueError("Data coverage must be between 0 and 100.")

    if score >= 80:
        classification = "Strong"
        summary = (
            "The company shows strong financial fundamentals "
            "based on the available metrics."
        )

    elif score >= 65:
        classification = "Good"
        summary = (
            "The company shows generally good financial fundamentals, "
            "although some areas may require attention."
        )

    elif score >= 50:
        classification = "Moderate"
        summary = (
            "The company shows mixed financial fundamentals. "
            "Some areas may be healthy while others need improvement."
        )

    else:
        classification = "Weak"
        summary = (
            "The available financial metrics indicate weaker "
            "fundamentals or areas requiring closer examination."
        )

    if coverage >= 80:
        coverage_assessment = "High data coverage."
        coverage_warning = None

    elif coverage >= 50:
        coverage_assessment = "Moderate data coverage."
        coverage_warning = (
            "Some financial metrics are missing. "
            "The score may not represent the complete financial picture."
        )

    else:
        coverage_assessment = "Low data coverage."
        coverage_warning = (
            "Many financial metrics are missing. "
            "The score may be incomplete and should be interpreted cautiously."
        )

    strengths = score_data.get("strengths", [])
    weaknesses = score_data.get("weaknesses", [])

    if not isinstance(strengths, list):
        raise TypeError("Strengths must be a list.")

    if not isinstance(weaknesses, list):
        raise TypeError("Weaknesses must be a list.")

    return {
        "overall_score": score,
        "classification": classification,
        "summary": summary,
        "coverage_pct": coverage,
        "coverage_assessment": coverage_assessment,
        "coverage_warning": coverage_warning,
        "strengths": strengths,
        "weaknesses": weaknesses,
        "limitations": (
            "This assessment reflects available financial fundamentals "
            "only. It does not account for stock valuation, market price, "
            "future performance, or all business risks. It is not a "
            "buy or sell recommendation."
        ),
    }
