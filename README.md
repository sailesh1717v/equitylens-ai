# EquityLens AI

An AI-assisted document intelligence project for exploring and retrieving information from Indian equity-market financial documents.

EquityLens AI currently focuses on the document-ingestion and semantic-retrieval foundation: extracting text from PDF reports, splitting it into overlapping chunks, generating embeddings, and storing searchable vectors with company and financial-year metadata.

> **Project status:** Early development. The repository currently contains the ingestion, embedding, vector-storage, and retrieval components. A complete financial-analysis or investment-advisory application is not yet implemented.

## Core capabilities

- **PDF extraction** — extracts page-level text from PDF documents with PyMuPDF.
- **Text chunking** — creates token-based chunks with configurable size and overlap using tiktoken.
- **Semantic embeddings** — encodes text with the `all-MiniLM-L6-v2` Sentence Transformers model.
- **Vector persistence** — stores document chunks, embeddings, and metadata in a local ChromaDB collection.
- **Metadata-aware retrieval** — searches relevant chunks and optionally filters by company and financial year.

## Architecture

```text
PDF financial document
        |
        v
  PDF Loader (PyMuPDF)
        |
        v
  Text Chunker (tiktoken)
        |
        v
  Embedding Model (Sentence Transformers)
        |
        v
  Vector Store (ChromaDB)
        |
        v
  Retriever (semantic search + metadata filters)
```

## Repository structure

```text
equitylens-ai/
├── ingestion/
│   ├── __init__.py
│   ├── embedding_model.py
│   ├── pdf_loader.py
│   ├── retriever.py
│   ├── text_chunker.py
│   ├── vector_store.py
│   ├── test_chunker.py
│   ├── test_embedding.py
│   ├── test_retriever.py
│   └── test_vector_store.py
├── data/                 # Local input documents and vector database (not tracked)
├── .gitignore
├── main.py
├── requirements.txt
└── README.md
```

## Getting started

### 1. Clone the repository

```bash
git clone https://github.com/sailesh1717v/equitylens-ai.git
cd equitylens-ai
```

### 2. Create and activate a virtual environment

```bash
python -m venv .venv
```

macOS / Linux:

```bash
source .venv/bin/activate
```

Windows PowerShell:

```powershell
.venv\\Scripts\\Activate.ps1
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Add a PDF document

Place a text-based PDF at:

```text
data/raw/equitylens_sample.pdf
```

The `data/raw/` directory is intentionally excluded from version control. Create it locally if it does not exist.

### 5. Run the current PDF extraction example

```bash
python main.py
```

The current `main.py` example loads the sample PDF and prints extracted page text. The chunking, embedding, storage, and retrieval modules can also be exercised through their corresponding scripts in `ingestion/`.

## Example: semantic retrieval

The retrieval module exposes:

```python
from ingestion.retriever import search_documents

results = search_documents(
    query="How did the company's revenue perform?",
    top_k=3,
    company="Sample Technology Services Ltd.",
    financial_year="FY2025",
)

for result in results:
    print(result["text"])
    print(result["metadata"])
    print(result["distance"])
```

This example assumes that documents have already been ingested into the local ChromaDB collection.

## Local data and privacy

The following local artifacts are excluded from Git:

- Environment files such as `.env` and `key.env`
- Python virtual environments and cache files
- Raw PDF documents under `data/raw/`
- The persistent ChromaDB database under `data/chroma_db/`

Do not commit API keys, credentials, private financial documents, or generated local databases.

## Current limitations

- The current entry point demonstrates PDF text extraction; it is not yet a complete end-to-end ingestion command.
- The repository does not currently include a user interface or API.
- Retrieval depends on documents being added to the local vector collection first.
- The project does not provide verified financial recommendations or investment advice.

## Planned development

- Build a repeatable end-to-end document ingestion pipeline.
- Add automated unit tests and test fixtures.
- Improve document parsing and metadata validation.
- Add an application/API layer for querying financial documents.
- Evaluate retrieval quality with representative financial questions.

## Author

**Sai Sailesh**  
GitHub: [@sailesh1717v](https://github.com/sailesh1717v)

---

This project is a software-development and learning project. Always verify information against original filings and reports.
