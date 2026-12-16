from pathlib import Path
from ingestion.pdf_loader import load_pdf
from ingestion.text_chunker import chunk_pages
from ingestion.document_validator import detect_file_type,validate_financial_content
from ingestion.image_loader import load_image
from ingestion.metadata_extractor import detect_company, detect_financial_year
from storage.embedding_model import generate_embedding
from storage.vector_store import store_chunks, get_collection_count
from retrieval.hybrid_retriever import hybrid_search
from retrieval.reranker import rerank_documents
from generation.answer_generator import generate_answer
from ingestion.document_classifier import classify_document
from market_data.financial_data_service import fetch_company_financial_data

def run_document_research():
    file_path = input("Enter the PDF or image file path: ").strip()
    if not file_path:
        print("A file path is required.")
        return

    validation = detect_file_type(file_path)

    if validation["status"] == "rejected":
        print(f"File rejected: {validation['reason']}")
        return

    if validation["file_type"] == "image":
        print("Image detected. Starting OCR processing...")
        pages = load_image(file_path)
    elif validation["file_type"] == "pdf":
        print("PDF detected. Extracting text (with OCR fallback for scanned pages)...")
        pages = load_pdf(file_path)
    else:
        print("Unsupported file type.")
        return

    if not pages:
        raise ValueError("No readable text found in the document.")

    content_validation = validate_financial_content(pages)
    if content_validation["status"] == "rejected":
        print(f"Document rejected: {content_validation['reason']}")
        return
    print(f"Content validation: {content_validation['reason']}")
    print(f"Matched groups: {content_validation['matched_groups']}")

    print(f"Pages extracted: {len(pages)}")

    document_type = classify_document(pages)
    print(f"Document Type: {document_type}")

    company = detect_company(pages)
    financial_year = detect_financial_year(pages)

    if not company:
        company = input("Enter the company name: ").strip()
    if not financial_year:
        financial_year = input("Enter the financial year (e.g. FY2025): ").strip()
    if not company or not financial_year:
        raise ValueError("Company name and financial year are required.")

    print("\nDocument Information:")
    print(f"Company: {company}")
    print(f"Financial Year: {financial_year}")
    print(f"Document Type: {document_type}")

    chunks = chunk_pages(
        pages,
        company=company,
        financial_year=financial_year,
        document_name=Path(file_path).name,
        document_type=document_type,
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

    results = hybrid_search(
        query,
        top_k=10,
        candidate_k=10,
        company=company,
        financial_year=financial_year
    )

    if not results:
        print("\nNo relevant information found.")
        return

    reranked_results = rerank_documents(
        query,
        results,
        top_k=5
    )
    print("\nDEBUG: RETRIEVED EVIDENCE")
    for index,result in enumerate(reranked_results,start=1):
        metadata=result["metadata"]
        print(f"\nSource {index}")
        print(f"Document: {metadata['document_name']}")
        print(f"Page: {metadata['page_number']}")
        print(f"Text:\n{result['text']}")

    if not reranked_results:
        print("\nNo relevant information found after reranking.")
        return

    print("\nGenerating AI answer...\n")

    answer = generate_answer(query, reranked_results)

    print("=" * 60)
    print("EQUITYLENS AI - FINANCIAL RESEARCH ANSWER")
    print("=" * 60)
    print(answer)
    print("=" * 60)

def run_financial_research():
    symbol = input("Enter stock symbol (e.g. INFY.NS): ").strip()

    if not symbol:
        print("Stock symbol is required.")
        return

    frequency = input("Choose frequency (annual/quarterly): ").strip().lower()

    if frequency not in ("annual", "quarterly"):
        print("Invalid frequency.")
        return

    try:
        print("\nFetching company financial data...")

        data = fetch_company_financial_data(
            symbol,
            frequency=frequency,
            historical_period="1y",
        )

        print("\n" + "=" * 60)
        print("EQUITYLENS AI - COMPANY FINANCIAL RESEARCH")
        print("=" * 60)

        print("\nCOMPANY PROFILE")
        for key, value in data["profile"].items():
            print(f"{key}: {value}")

        print("\nRECENT STOCK PRICES")
        print(data["historical_data"].tail().to_string())

        for statement_type, statement in (
            data["financial_statements"].items()
        ):
            print(f"\n{statement_type.upper()} STATEMENT")
            print(statement.head(10).to_string(index=False))

    except Exception as error:
        print(f"\nFinancial research failed: {error}")

def main():
    print("\n========== EQUITYLENS AI ==========")
    print("1. Document Research")
    print("2. Company Financial Research")

    choice = input("\nSelect an option (1 or 2): ").strip()

    if choice == "1":
        run_document_research()
    elif choice == "2":
        run_financial_research()
    else:
        print("Invalid selection.")


if __name__ == "__main__":
    main()
