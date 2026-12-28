def calculate_financial_answer_quality(
    groundedness_result,
    evidence_result,
):
    groundedness_rate = groundedness_result.get(
        "groundedness_rate", 0.0
    )
    verification_rate = evidence_result.get(
        "verification_rate", 0.0
    )

    unsupported_claims = groundedness_result.get(
        "unsupported_claims", 0
    )

    reliability_score = (
        groundedness_rate * 0.6
        + verification_rate * 0.4
    )

    if unsupported_claims > 0:
        quality_status = "needs_review"
    elif reliability_score >= 90:
        quality_status = "high"
    elif reliability_score >= 70:
        quality_status = "moderate"
    else:
        quality_status = "low"

    return {
        "groundedness_rate": groundedness_rate,
        "evidence_verification_rate": verification_rate,
        "unsupported_claims": unsupported_claims,
        "reliability_score": round(reliability_score, 2),
        "quality_status": quality_status,
    }