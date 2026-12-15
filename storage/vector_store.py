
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
        raise ValueError(
            "Number of chunks and embeddings must match"
        )

    if not chunks:
        return

    document_hash = generate_document_hash(chunks)
    first_chunk = chunks[0]

    existing_document = collection.get(
        where={"document_hash": document_hash},
        include=["metadatas"]
    )

    if existing_document["ids"]:
        matching_ids = []

        for index, metadata in enumerate(
            existing_document["metadatas"]
        ):
            if (
                metadata["company"] == first_chunk["company"]
                and metadata["document_name"] == first_chunk["document_name"]
            ):
                matching_ids.append(
                    existing_document["ids"][index]
                )

        if matching_ids:
            matching_metadata = [
                existing_document["metadatas"][index]
                for index, existing_id in enumerate(
                    existing_document["ids"]
                )
                if existing_id in matching_ids
            ]

            existing_years = {
                metadata["financial_year"]
                for metadata in matching_metadata
            }

            existing_types = {
                metadata.get("document_type", "unknown")
                for metadata in matching_metadata
            }

            if (
                existing_years == {first_chunk["financial_year"]}
                and existing_types == {first_chunk.get("document_type","unknown")}
            ):
                print(
                    "Duplicate document detected. Skipping storage."
                )
                return

            print(
                "Document metadata changed. Updating stored records."
            )

            collection.delete(ids=matching_ids)

        else:
            print(
                "Duplicate content detected. Skipping storage."
            )
            return

    collection.delete(
        where={
            "$and": [
                {"company": first_chunk["company"]},
                {"document_name": first_chunk["document_name"]}
            ]
        }
    )

    collection.upsert(
        ids=[
            f'{chunk["company"]}_{chunk["financial_year"]}_'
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
                "document_type": chunk.get("document_type","unknown"),
                "page_number": chunk["page_number"],
                "document_hash": document_hash
            }
            for chunk in chunks
        ]
    )


def get_collection_count():
    return collection.count()
