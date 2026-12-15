
import re

from rank_bm25 import BM25Okapi
from storage.vector_store import collection

def tokenize(text):
    """
    Convert text into lowercase word tokens.
    """
    return re.findall(r"\b\w+\b", text.lower())

def search_documents_bm25(
    query,
    top_k=3,
    company=None,
    financial_year=None
):
    """
    Retrieve relevant document chunks using BM25 keyword search.
    """

    if not query.strip():
        raise ValueError("Search query cannot be empty")

    if top_k <= 0:
        raise ValueError("top_k must be greater than zero")

    if collection.count() == 0:
        return []

    filters = []

    if company:
        filters.append({"company": {"$eq": company}})

    if financial_year:
        filters.append({"financial_year": {"$eq": financial_year}})

    query_args = {
        "include": ["documents", "metadatas"]
    }

    if filters:
        if len(filters) == 1:
            query_args["where"] = filters[0]
        else:
            query_args["where"] = {"$and": filters}

    stored_data = collection.get(**query_args)

    documents = stored_data["documents"]

    if not documents:
        return []

    tokenized_documents = [
        tokenize(document)
        for document in documents
    ]

    bm25 = BM25Okapi(tokenized_documents)

    tokenized_query = tokenize(query)

    if not tokenized_query:
        return []

    scores = bm25.get_scores(tokenized_query)

    ranked_indices = sorted(
        range(len(scores)),
        key=lambda index: scores[index],
        reverse=True
    )

    results = []

    for index in ranked_indices[:top_k]:

        if scores[index] <= 0:
            continue

        results.append({
            "id": stored_data["ids"][index],
            "text": documents[index],
            "metadata": stored_data["metadatas"][index],
            "score": float(scores[index])
        })

    return results
