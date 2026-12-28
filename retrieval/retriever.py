from storage.embedding_model import generate_embedding
from storage.vector_store import collection

def search_documents(query, top_k=3, company=None, financial_year=None):
    if not query.strip():
        raise ValueError("Search query cannot be empty")
    if top_k <= 0:
        raise ValueError("top_k must be greater than zero")
    if collection.count() == 0:
        return []

    query_embedding = generate_embedding(query)

    filters = []

    if company:
        filters.append({
            "company": {"$eq": company.strip().lower()}
        })

    if financial_year:
        filters.append({
            "financial_year": {"$eq": financial_year.strip().upper()}
        })

    query_args = {
        "query_embeddings": [query_embedding.tolist()],
        "n_results": min(top_k, collection.count())
    }

    if filters:
        query_args["where"] = filters[0] if len(filters) == 1 else {"$and": filters}

    results = collection.query(**query_args)

    retrieved_chunks = []

    if not results["documents"] or not results["documents"][0]:
        return retrieved_chunks

    for i in range(len(results["documents"][0])):
        retrieved_chunks.append({
            "text": results["documents"][0][i],
            "metadata": results["metadatas"][0][i],
            "distance": results["distances"][0][i]
        })

    return retrieved_chunks
