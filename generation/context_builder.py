def build_context(retrieved_documents):
    """
    Prepare retrieved document chunks as structured
    context for the LLM.
    """

    if not retrieved_documents:
        return ""

    context_parts = []

    for index, document in enumerate(retrieved_documents, start=1):
        metadata = document.get("metadata", {})

        company = metadata.get("company", "Unknown company")
        financial_year = metadata.get(
            "financial_year", "Unknown year"
        )
        document_name = metadata.get(
            "document_name", "Unknown document"
        )
        page_number = metadata.get(
            "page_number", "Unknown page"
        )

        text = document.get("text", "").strip()

        if not text:
            continue

        context_part = f"""
[Source {index}]
Company: {company}
Document metadata financial year: {financial_year}
Note: This is the document's metadata year. It does not
necessarily represent the reporting period of every figure.
Determine the actual reporting period from the financial
statement headings and table column labels.
Document: {document_name}
Page: {page_number}

Content:
{text}
"""
        context_parts.append(context_part.strip())

    return "\n\n".join(context_parts)
