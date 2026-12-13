from ingestion.embedding_model import generate_embedding

text = "The compant's revenue increased by 15% in FY2025."
embedding=generate_embedding(text)

print("Embedding generated successfully!")
print("Vector dimensions:", embedding.shape)
print("First 10 values:", embedding[:10])