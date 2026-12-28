from intelligence.evidence_validator import validate_business_evidence
from evaluation.rag_accuracy_evaluator import evaluate_evidence_verification
from evaluation.answer_groundedness_evaluator import evaluate_answer_groundedness
from evaluation.financial_answer_quality import calculate_financial_answer_quality

def evaluate_financial_answer(answer, evidence_records, retrieved_documents):
    evidence_validation = validate_business_evidence(
        evidence_records,
        retrieved_documents,
    )

    evidence_evaluation = evaluate_evidence_verification(
        evidence_validation,
    )

    groundedness_evaluation = evaluate_answer_groundedness(
        answer,
        evidence_validation["verified"],
    )

    quality_evaluation = calculate_financial_answer_quality(
        groundedness_evaluation,
        evidence_evaluation,
    )

    return {
        "evidence_validation": evidence_validation,
        "evidence_evaluation": evidence_evaluation,
        "groundedness_evaluation": groundedness_evaluation,
        "quality_evaluation": quality_evaluation,
    }