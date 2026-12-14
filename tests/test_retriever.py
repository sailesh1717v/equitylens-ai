
from retrieval.retriever import search_documents

query = "How did the company's revenue perform in FY2025?"

print("Test 1: Normal semantic search")

results = search_documents(query, top_k=3)

for result in results:
    print(result["metadata"])
    print("Text:", result["text"][:200])

print("\nTest 2: Company filter")

results = search_documents(
    query,
    top_k=3,
    company="Sample Technology Services Ltd."
)

print("Results:", len(results))

print("\nTest 3: Financial year filter")

results = search_documents(
    query,
    top_k=3,
    financial_year="FY2025"
)

print("Results:", len(results))

print("\nTest 4: Non-existent company")

results = search_documents(
    query,
    company="Unknown Company Ltd."
)

print("Results:", len(results))

print("\nTest 5: Empty query")

try:
    search_documents("")
except ValueError as e:
    print("Validation passed:", e)


print("\nTest 6: Invalid top_k")

try:
    search_documents("Revenue growth", top_k=0)
except ValueError as e:
    print("Validation passed:", e)

