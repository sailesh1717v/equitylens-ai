from pprint import pprint
from intelligence.business_research_service import (
    research_company_business,
)

print("\nEQUITYLENS AI - BUSINESS INTELLIGENCE TEST")
print("=" * 60)

result = research_company_business(
    company="Sample Technology Services Ltd.",
    financial_year="FY2025",
    top_k=3,
)

print("\nSTATUS:", result["status"])
print("COMPANY:", result["company"])
print("UNIQUE RETRIEVED CHUNKS:", result["retrieved_document_count"])

if result["status"] == "success":
    print("\nBUSINESS INTELLIGENCE PROFILE")
    print("=" * 60)

    pprint(result["business_intelligence"])
    print("\nEVIDENCE VALIDATION")
    print("=" * 60)

    validation = result["evidence_validation"]

    print("Verified claims:", validation["verified_count"])
    print("Rejected claims:", validation["rejected_count"])

    print("\nVERIFIED EVIDENCE:")
    pprint(validation["verified"])

    print("\nREJECTED EVIDENCE:")
    pprint(validation["rejected"])

    print("\nSOURCE DOCUMENTS")
    print("=" * 60)

    pprint(result["sources"])

else:
    print("\nMESSAGE:", result.get("message"))

print("\nTEST COMPLETED")
