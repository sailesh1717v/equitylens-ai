from evaluation.financial_benchmark import get_financial_benchmark

def evaluate_benchmark_answers(answers):
    if not isinstance(answers, list):
        raise TypeError("Answers must be a list.")

    benchmark = get_financial_benchmark()
    results = []

    for index, item in enumerate(benchmark):
        answer = answers[index] if index < len(answers) else ""

        if not isinstance(answer, str):
            answer = ""

        answer_text = answer.casefold()

        keyword_matches = [
            keyword
            for keyword in item["required_keywords"]
            if keyword.casefold() in answer_text
        ]

        keyword_score = (
            len(keyword_matches) / len(item["required_keywords"]) * 100
            if item["required_keywords"]
            else 0.0
        )

        results.append({
            "question": item["question"],
            "answer": answer,
            "keyword_matches": keyword_matches,
            "keyword_score": round(keyword_score, 2),
            "benchmark_status": "passed" if keyword_score >= 50 else "failed",
        })

    total = len(results)
    passed = sum(
        result["benchmark_status"] == "passed"
        for result in results
    )

    return {
        "total_questions": total,
        "passed_questions": passed,
        "failed_questions": total - passed,
        "benchmark_score": round(passed / total * 100, 2) if total else 0.0,
        "results": results,
    }