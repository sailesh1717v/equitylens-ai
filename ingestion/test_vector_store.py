
from ingestion.pdf_loader import load_pdf
from ingestion.text_chunker import chunk_pages
from ingestion.embedding_model import generate_embedding
from ingestion.vector_store import store_chunks, get_collection_count

file_path = "data/raw/equitylens_sample.pdf"

pages = load_pdf(file_path)

chunks = chunk_pages(
    pages,
    company="Sample Technology Services Ltd.",
    financial_year="FY2025",
    document_name="equitylens_sample.pdf"
)

embeddings = [
    generate_embedding(chunk["text"])
    for chunk in chunks
]

store_chunks(chunks, embeddings)

print("Document stored successfully!")
print("Total chunks:", len(chunks))
print("Total records in ChromaDB:", get_collection_count())
