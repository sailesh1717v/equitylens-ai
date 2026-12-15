from retrieval.bm25_retriever import search_documents_bm25
from retrieval.retriever import search_documents
from retrieval.query_rewriter import rewrite_query
from retrieval.hybrid_retriever import (
    reciprocal_rank_fusion,
    hybrid_search
)


EVALUATION_DATASET = [
    {
        "question": "What was Infosys operating profit in Q2 FY2026 in INR?",
        "expected_pages": [3]
    },
    {
        "question": "What was Infosys net profit after non-controlling interests in Q2 FY2026?",
        "expected_pages": [3]
    },
    {
        "question": "What was the operating profit margin for the quarter ended September 2025?",
        "expected_pages": [1]
    },
    {
        "question": "What were cash and cash equivalents as of September 30, 2025?",
        "expected_pages": [3]
    },
    {
        "question": "What percentage of Infosys was held by promoters as of September 30, 2025?",
        "expected_pages": [6]
    }
]

def unique_page_ranking(results):
    """Keep only the first occurrence of each page."""
    ranked_pages = []

    for result in results:
        page = result["metadata"]["page_number"]
        if page not in ranked_pages:
            ranked_pages.append(page)

    return ranked_pages

def calculate_metrics(ranked_pages, expected_pages, k=5):
    """Calculate page-level Recall@K and Reciprocal Rank."""

    relevant_found = any(
        page in expected_pages
        for page in ranked_pages[:k]
    )

    reciprocal_rank = 0.0

    for rank, page in enumerate(ranked_pages, start=1):
        if page in expected_pages:
            reciprocal_rank = 1 / rank
            break

    return {
        f"Recall@{k}": int(relevant_found),
        "MRR": reciprocal_rank
    }

def evaluate_method(method_name, retrieval_function):
    print(f"\n{'=' * 65}")
    print(f"EVALUATING: {method_name}")
    print("=" * 65)

    recall_scores = []
    reciprocal_ranks = []

    for item in EVALUATION_DATASET:
        question = item["question"]
        expected_pages = item["expected_pages"]

        results = retrieval_function(question)
        ranked_pages = unique_page_ranking(results)

        metrics = calculate_metrics(
            ranked_pages,
            expected_pages
        )

        recall_scores.append(metrics["Recall@5"])
        reciprocal_ranks.append(metrics["MRR"])

        print(f"\nQuestion: {question}")
        print(f"Expected pages: {expected_pages}")
        print(f"Retrieved pages: {ranked_pages}")
        print(f"Recall@5: {metrics['Recall@5']}")
        print(f"Reciprocal Rank: {metrics['MRR']:.3f}")

    average_recall = sum(recall_scores) / len(recall_scores)
    average_mrr = sum(reciprocal_ranks) / len(reciprocal_ranks)

    print(f"\nAverage Recall@5: {average_recall:.3f}")
    print(f"Mean Reciprocal Rank: {average_mrr:.3f}")

    return average_recall, average_mrr


def main():
    company = "Infosys Limited"
    financial_year = "FY2025"

    evaluate_method(
        "BM25",
        lambda query: search_documents_bm25(
            query,
            top_k=10,
            company=company,
            financial_year=financial_year
        )
    )

    evaluate_method(
        "Vector Search",
        lambda query: search_documents(
            query,
            top_k=10,
            company=company,
            financial_year=financial_year
        )
    )

    def hybrid_without_reranking(query):
        rewritten_query = rewrite_query(query)

        bm25_results = search_documents_bm25(
            rewritten_query,
            top_k=10,
            company=company,
            financial_year=financial_year
        )

        vector_results = search_documents(
            rewritten_query,
            top_k=10,
            company=company,
            financial_year=financial_year
        )

        return reciprocal_rank_fusion(
            bm25_results,
            vector_results,
            top_k=10
        )

    evaluate_method(
        "Hybrid Search (RRF)",
        hybrid_without_reranking
    )

    evaluate_method(
        "Hybrid Search + Reranking",
        lambda query: hybrid_search(
            query,
            top_k=10,
            candidate_k=10,
            company=company,
            financial_year=financial_year
        )
    )


if __name__ == "__main__":
    main()
