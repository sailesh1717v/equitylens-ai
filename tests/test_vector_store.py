import unittest

from storage.embedding_model import generate_embedding
from storage.vector_store import (
    collection,
    store_chunks,
    generate_document_hash
)


class TestVectorStore(unittest.TestCase):

    def setUp(self):
        self.company = "Duplicate Test Company"
        self.financial_year = "FY2025"
        self.document_name = "test_report.pdf"

        # Remove previous test records
        collection.delete(
            where={"company": self.company}
        )

        self.chunks = [
            {
                "chunk_id": 1,
                "company": self.company,
                "financial_year": self.financial_year,
                "document_name": self.document_name,
                "page_number": 1,
                "text": "Revenue for FY2025 was INR 100 crore."
            }
        ]

        self.embeddings = [
            generate_embedding(self.chunks[0]["text"]).tolist()
        ]

    def tearDown(self):
        collection.delete(
            where={"company": self.company}
        )

    def test_document_hash_is_consistent(self):
        first_hash = generate_document_hash(self.chunks)
        second_hash = generate_document_hash(self.chunks)

        self.assertEqual(first_hash, second_hash)

    def test_duplicate_document_is_not_stored(self):
        store_chunks(self.chunks, self.embeddings)

        count_after_first_upload = collection.count()

        duplicate_chunks = [
            {
                **self.chunks[0],
                "document_name": "another_report.pdf"
            }
        ]

        store_chunks(duplicate_chunks, self.embeddings)

        count_after_second_upload = collection.count()

        self.assertEqual(
            count_after_first_upload,
            count_after_second_upload
        )
    def test_different_document_is_stored(self):
        different_chunks = [
            {
                **self.chunks[0],
                "text": "Revenue for FY2025 was INR 250 crore."
            }
        ]

        different_embeddings = [
            generate_embedding(different_chunks[0]["text"]).tolist()
        ]

        store_chunks(different_chunks, different_embeddings)

        new_hash = generate_document_hash(different_chunks)

        result = collection.get(
            where={"document_hash": new_hash},
            include=["documents", "metadatas"]
        )

        self.assertEqual(len(result["ids"]), 1)
        self.assertEqual(
            result["documents"][0],
            "Revenue for FY2025 was INR 250 crore."
    )


if __name__ == "__main__":
    unittest.main()