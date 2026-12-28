FINANCIAL_BENCHMARK = [
    {
        "question": "What are the company's main revenue sources?",
        "expected_fields": ["revenue_sources"],
        "required_keywords": ["revenue"],
    },
    {
        "question": "What products and services does the company offer?",
        "expected_fields": ["products_services"],
        "required_keywords": ["products", "services"],
    },
    {
        "question": "What are the company's key business risks?",
        "expected_fields": ["business_risks"],
        "required_keywords": ["risk"],
    },
    {
        "question": "What competitive advantages does the company have?",
        "expected_fields": ["competitive_advantages"],
        "required_keywords": ["competitive"],
    },
    {
        "question": "Describe the company's business segments.",
        "expected_fields": ["business_segments"],
        "required_keywords": ["segment"],
    },
    {
        "question": "Give an overview of the company's business.",
        "expected_fields": ["business_overview"],
        "required_keywords": ["company"],
    },
]

def get_financial_benchmark():
    return FINANCIAL_BENCHMARK.copy()