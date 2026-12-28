import re

def normalize_claim(claim):
    return re.sub(r"\s+", " ", claim).strip().casefold()

def evaluate_answer_groundedness(answer, verified_evidence):
    if not isinstance(answer, str):
        raise TypeError("Answer must be a string.")

    if not isinstance(verified_evidence, list):
        raise TypeError("Verified evidence must be a list.")

    claims = [
        sentence.strip()
        for sentence in re.split(r"(?<=[.!?])\s+", answer)
        if sentence.strip()
    ]

    evidence_texts = [
        normalize_claim(record.get("claim", ""))
        for record in verified_evidence
        if isinstance(record, dict)
    ]

    grounded = []
    unsupported = []

    for claim in claims:
        normalized_claim = normalize_claim(claim)

        if any(
            evidence and (
                evidence in normalized_claim
                or normalized_claim in evidence
            )
            for evidence in evidence_texts
        ):
            grounded.append(claim)
        else:
            unsupported.append(claim)

    total = len(claims)
    grounded_rate = len(grounded) / total * 100 if total else 0.0

    return {
        "total_claims": total,
        "grounded_claims": len(grounded),
        "unsupported_claims": len(unsupported),
        "groundedness_rate": round(grounded_rate, 2),
        "unsupported_claim_list": unsupported,
        "evaluation_status": "completed" if total else "no_claims",
    }