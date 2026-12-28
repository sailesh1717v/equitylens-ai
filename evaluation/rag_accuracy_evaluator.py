def evaluate_evidence_verification(result):
    verified_count = result.get("verified_count", 0)
    rejected_count = result.get("rejected_count", 0)
    total = verified_count + rejected_count

    verification_rate = (
        verified_count / total * 100
        if total > 0
        else 0.0
    )

    rejection_rate = (
        rejected_count / total * 100
        if total > 0
        else 0.0
    )

    return {
        "total_evidence": total,
        "verified_evidence": verified_count,
        "rejected_evidence": rejected_count,
        "verification_rate": round(verification_rate, 2),
        "rejection_rate": round(rejection_rate, 2),
        "evaluation_status": (
            "completed" if total > 0 else "no_evidence"
        ),
    }