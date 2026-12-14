import argparse
from pathlib import Path

from ingestion.document_validator import detect_file_type
from ingestion.image_loader import load_image
from ingestion.pdf_loader import load_pdf
from ingestion.text_chunker import chunk_pages
from retrieval.retriever import search_documents
from storage.embedding_model import generate_embedding
from storage.vector_store import get_collection_count, store_chunks


def main():
    parser = argparse.ArgumentParser(
        description="Ingest a financial PDF or image and search its contents."
    )
    parser.add_argument(
        "file",
        nargs="?",
        default="data/raw/financial_report_fixed.png",
        help="Path to a PDF, PNG, or JPEG file.",
    )
    args = parser.parse_args()

    file_path = Path(args.file)
    validation = detect_file_type(file_path)

    if validation["status"] == "rejected":
        print(f"File rejected: {validation['reason']}")
        return

    if validation["file_type"] == "image":
        print("Image detected. Extracting text with OCR...")
        pages = load_image(file_path)
    elif validation["file_type"] == "pdf":
        print("PDF detected. Extracting text...")
        pages = load_pdf(file_path)
    else:
        print("Unsupported file type.")
        return

    if not pages:
        raise ValueError("No readable text found in the document.")

    print(f"Pages extracted: {len(pages)}")

    company = "Sample Technology Services Ltd."
    financial_year = "FY2025"

    chunks = chunk_pages(
        pages,
        company=company,
        financial_year=financial_year,
        document_name=file_path.name,
    )
    print(f"Chunks created: {len(chunks)}")

    embeddings = [
        generate_embedding(chunk["text"]).tolist()
        for chunk in chunks
    ]
    print(f"Embeddings generated: {len(embeddings)}")

    store_chunks(chunks, embeddings)
    print(f"Total records in ChromaDB: {get_collection_count()}")

    query = input("\nAsk a question about the document: ").strip()
    if not query:
        print("Search query cannot be empty.")
        return

    results = search_documents(
        query,
        top_k=3,
        company=company,
        financial_year=financial_year,
    )

    if not results:
        print("\nNo relevant information found.")
        return

    print("\nRelevant information:\n")
    for index, result in enumerate(results, start=1):
        metadata = result["metadata"]
        print(f"Result {index}")
        print(f"Company: {metadata['company']}")
        print(f"Financial Year: {metadata['financial_year']}")
        print(f"Document: {metadata['document_name']}")
        print(f"Page: {metadata['page_number']}")
        print(f"Distance: {result['distance']:.4f}")
        print(f"Text:\n{result['text']}")
        print("-" * 60)


if __name__ == "__main__":
    main()
