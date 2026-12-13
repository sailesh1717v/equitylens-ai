
import tiktoken
from ingestion.pdf_loader import load_pdf
from ingestion.text_chunker import chunk_pages

file_path = "data/raw/equitylens_sample.pdf"

pages = load_pdf(file_path)
chunks = chunk_pages(
    pages,
    company="Sample Technology Services Ltd.",
    financial_year="FY2025",
    document_name="equitylens_sample.pdf"
)

encoding = tiktoken.get_encoding("cl100k_base")

print("Total pages:", len(pages))
print("Total chunks:", len(chunks))

for chunk in chunks:
    print("\nChunk ID:", chunk["chunk_id"])
    print("Page Number:", chunk["page_number"])
    print("Token Count:", len(encoding.encode(chunk["text"])))
    print("Text:", chunk["text"][:150])
    print("Company:", chunk["company"])
    print("Financial Year:", chunk["financial_year"])
    print("Document:", chunk["document_name"])

print("\nTesting invalid chunk settings:")

try:
    chunk_pages(
        pages,
        company="Test",
        financial_year="FY2025",
        document_name="test.pdf",
        chunk_size=100,
        overlap=100
    )
except ValueError as e:
    print("Validation passed:", e)