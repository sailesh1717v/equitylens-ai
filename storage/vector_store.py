
import chromadb
import hashlib
import re

client = chromadb.PersistentClient(path="data/chroma_db")

collection = client.get_or_create_collection(
    name="equitylens_documents"
)

def generate_document_hash(chunks):
    document_text = " ".join(
        chunk["text"] for chunk in chunks
    )

    normalized_text = re.sub(
        r"\s+", " ", document_text
    ).strip().lower()

    return hashlib.sha256(
        normalized_text.encode("utf-8")
    ).hexdigest()

def store_chunks(chunks, embeddings):
    if len(chunks) != len(embeddings):
        raise ValueError("Number of chunks and embeddings must match")

    if not chunks:
        return

    document_hash = generate_document_hash(chunks)

    existing_document = collection.get(
        where = {"document_hash": document_hash},
        include = []
    )
    if existing_document["ids"]:
        print("Duplicate document detected. Skipping storage.")
        return

    first_chunk = chunks[0]

    collection.delete(
        where={
            "$and": [
                {"company": first_chunk["company"]},
                {"financial_year": first_chunk["financial_year"]},
                {"document_name":  first_chunk["document_name"]}
            ]
        }

    )

    collection.upsert(
        ids=[
            f'{chunk["company"]}_{chunk["financial_year"]}_{chunk["document_name"]}_{chunk["chunk_id"]}'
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
                "page_number": chunk["page_number"],
                "document_hash": document_hash
            }
            for chunk in chunks
        ]
    )


def get_collection_count():
    return collection.count()
