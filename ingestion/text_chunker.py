import tiktoken

def chunk_pages(
    pages,
    company,
    financial_year,
    document_name,
    document_type="unknown",
    chunk_size=500,
    overlap=100
):
    if chunk_size <= 0:
        raise ValueError("Chunk size must be greater than zero")

    if overlap < 0:
        raise ValueError("Overlap cannot be negative")

    if overlap >= chunk_size:
        raise ValueError("Overlap must be smaller than chunk size")

    encoding = tiktoken.get_encoding("cl100k_base")

    chunks = []
    chunk_id = 1
    step = chunk_size - overlap

    for page in pages:
        tokens = encoding.encode(page["text"])
        start = 0

        while start < len(tokens):
            end = start + chunk_size
            chunk_tokens = tokens[start:end]

            chunks.append({
                "chunk_id": chunk_id,
                "company": company,
                "financial_year": financial_year,
                "document_name": document_name,
                "document_type": document_type,
                "page_number": page["page_number"],
                "text": encoding.decode(chunk_tokens)
            })

            chunk_id += 1
            start += step

    return chunks
