
import chromadb

client = chromadb.PersistentClient(path="data/chroma_db")

collection = client.get_or_create_collection(
    name="equitylens_documents"
)


def store_chunks(chunks, embeddings):
    if len(chunks) != len(embeddings):
        raise ValueError("Number of chunks and embeddings must match")

    if not chunks:
        return

    collection.upsert(
        ids=[
            f'{chunk["document_name"]}_{chunk["chunk_id"]}'
            for chunk in chunks
        ],
        embeddings=embeddings,
        documents=[
            chunk["text"]
            for chunk in chunks
        ],
        metadatas=[
            {
                "company": chunk["company"],
                "financial_year": chunk["financial_year"],
                "document_name": chunk["document_name"],
                "page_number": chunk["page_number"]
            }
            for chunk in chunks
        ]
    )


def get_collection_count():
    return collection.count()
