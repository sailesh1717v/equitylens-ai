from evaluation.financial_benchmark import get_financial_benchmark

def test_benchmark_has_six_questions():
    assert len(get_financial_benchmark()) == 6

def test_benchmark_questions_are_present():
    benchmark = get_financial_benchmark()
    assert all(item["question"] for item in benchmark)

def test_benchmark_expected_fields_are_present():
    benchmark = get_financial_benchmark()
    assert all(item["expected_fields"] for item in benchmark)

def test_benchmark_required_keywords_are_present():
    benchmark = get_financial_benchmark()
    assert all(item["required_keywords"] for item in benchmark)

def test_benchmark_fields_are_valid():
    valid_fields = {
        "business_overview",
        "products_services",
        "business_segments",
        "competitive_advantages",
        "business_risks",
        "revenue_sources",
    }

    for item in get_financial_benchmark():
        assert set(item["expected_fields"]).issubset(valid_fields)