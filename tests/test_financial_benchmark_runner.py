from evaluation.financial_benchmark_runner import evaluate_benchmark_answers

def test_all_answers_pass():
    answers = [
        "Company revenue comes from revenue sources.",
        "The company offers products and services.",
        "The company faces business risk.",
        "The company has competitive advantages.",
        "The company operates several business segments.",
        "The company overview describes the business.",
    ]

    result = evaluate_benchmark_answers(answers)

    assert result["total_questions"] == 6
    assert result["passed_questions"] == 6
    assert result["benchmark_score"] == 100.0

def test_all_answers_fail():
    answers = ["Unknown answer"] * 6

    result = evaluate_benchmark_answers(answers)

    assert result["failed_questions"] == 6
    assert result["benchmark_score"] == 0.0

def test_partial_benchmark_score():
    answers = [
        "Company revenue comes from revenue sources.",
        "Unknown answer",
        "The company faces business risk.",
        "Unknown answer",
        "The company operates several business segments.",
        "Unknown answer",
    ]

    result = evaluate_benchmark_answers(answers)

    assert result["passed_questions"] == 3
    assert result["benchmark_score"] == 50.0
    
def test_empty_answers():
    result = evaluate_benchmark_answers([])

    assert result["total_questions"] == 6
    assert result["failed_questions"] == 6
    assert result["benchmark_score"] == 0.0

def test_result_contains_question_details():
    result = evaluate_benchmark_answers(["Unknown answer"] * 6)

    assert len(result["results"]) == 6
    assert all("keyword_score" in item for item in result["results"])

def test_fewer_answers_still_evaluates_all_questions():
    result = evaluate_benchmark_answers(["Company revenue sources."])

    assert result["total_questions"] == 6
    assert result["failed_questions"] == 5

def test_extra_answers_are_ignored():
    result = evaluate_benchmark_answers(["Unknown answer"] * 10)

    assert result["total_questions"] == 6

def test_invalid_answers_type():
    try:
        evaluate_benchmark_answers(None)
    except TypeError:
        return

    assert False

def test_non_string_answers_are_handled():
    result = evaluate_benchmark_answers([None, 123, {}, [], True, "Company overview."])

    assert result["total_questions"] == 6
    assert result["results"][0]["answer"] == ""