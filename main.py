from ingestion.pdf_loader import load_pdf
from ingestion.text_chunker import chunk_pages
from storage.embedding_model import generate_embedding
from storage.vector_store import store_chunks,get_collection_count
from retrieval.retriever import search_documents

def main():
    file_path = "data/raw/equitylens_sample.pdf"
    pages = load_pdf(file_path)

    if not pages:
        raise ValueError("No readable text found in the PDF.")
    
    print(f"Pages extracted: {len(pages)}")

    chunks = chunk_pages(
        pages,
        company = "Sample Technology Services Ltd.",
        financial_year = "FY2025",
        document_name = "equitylens_sample.pdf"
    )
    print(f"Chunk created: {len(chunks)}")

    embeddings = [
        generate_embedding(chunk["text"]).tolist()
        for chunk in chunks
    ]
    print(f"Embeddings generated: {len(embeddings)}")

    store_chunks(chunks,embeddings)
    print(f"Total records in ChromaDB: {get_collection_count()}")

    query = input("\nAsk a question about the document: ")

    results = search_documents(
        query,
        top_k = 3,
        company = "Sample Technology Services Ltd.",
        financial_year = "FY2025"
    )

    if not results:
        print("\nNo relaevant information found.")
        return
    
    print("\nRelavant information:\n")
    for index, result in enumerate(results,start=1):
        print(f"Result {index}")
        print(f"Company: {result['metadata']['company']}")
        print(f"Financial Year: {result['metadata']['financial_year']}")
        print(f"Page: {result['metadata']['page_number']}")
        print(f"Distance: {result['distance']:.4f}")
        print(f"Text:\n{result['text']}")
        print("-"*60)

if __name__ == "__main__":
    main()