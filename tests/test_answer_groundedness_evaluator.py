from evaluation.answer_groundedness_evaluator import evaluate_answer_groundedness

def test_fully_grounded_answer():
    answer = "The company provides IT services."
    evidence = [{"claim": "The company provides IT services."}]

    result = evaluate_answer_groundedness(answer, evidence)

    assert result["grounded_claims"] == 1
    assert result["groundedness_rate"] == 100.0

def test_unsupported_answer():
    answer = "The company provides IT services. It plans to expand globally."
    evidence = [{"claim": "The company provides IT services."}]

    result = evaluate_answer_groundedness(answer, evidence)

    assert result["unsupported_claims"] == 1
    assert result["groundedness_rate"] == 50.0

def test_empty_answer():
    result = evaluate_answer_groundedness("", [])

    assert result["total_claims"] == 0
    assert result["evaluation_status"] == "no_claims"

def test_invalid_answer_type():
    try:
        evaluate_answer_groundedness(None, [])
    except TypeError:
        return

    assert False

def test_invalid_evidence_type():
    try:
        evaluate_answer_groundedness("Test answer.", None)
    except TypeError:
        return

    assert False