# EquityLens AI

An AI-assisted document intelligence project for exploring and retrieving information from Indian equity-market financial documents.

EquityLens AI is currently focused on the foundations of a financial-document retrieval system: PDF text extraction, token-based chunking, semantic embeddings, persistent vector storage, and metadata-filtered retrieval.

> **Project status:** Early development. The repository contains working building blocks for document ingestion and semantic retrieval. It is not yet a complete financial-analysis platform, investment-advisory product, or deployed application.

## Overview

The current pipeline is designed to:

1. Extract page-level text from PDF reports.
2. Split extracted text into overlapping token-based chunks.
3. Generate vector embeddings for each chunk.
4. Store text, embeddings, and document metadata in ChromaDB.
5. Retrieve relevant chunks using semantic similarity and optional metadata filters.

## Technology stack

| Component | Technology | Purpose |
|---|---|---|
| PDF processing | PyMuPDF | Extract text from PDF pages |
| Tokenization | tiktoken | Create token-based text chunks |
| Embeddings | Sentence Transformers | Generate semantic vectors |
| Embedding model | `all-MiniLM-L6-v2` | Encode document text and queries |
| Vector database | ChromaDB | Persist and search embeddings |
| Language | Python | Application logic |

## Architecture

```text
                 Financial PDF
                       |
                       v
              PDF text extraction
                  (PyMuPDF)
                       |
                       v
                Text chunking
                  (tiktoken)
                       |
                       v
              Embedding generation
          (Sentence Transformers)
                       |
                       v
                Vector storage
                  (ChromaDB)
                       |
                       v
               Semantic retrieval
          (query + metadata filters)
```

## Repository structure

```text
equitylens-ai/
├── ingestion/
│   ├── __init__.py
│   ├── pdf_loader.py
│   └── text_chunker.py
├── retrieval/
│   ├── __init__.py
│   └── retriever.py
├── storage/
│   ├── __init__.py
│   ├── embedding_model.py
│   └── vector_store.py
├── tests/
│   ├── __init__.py
│   ├── test_chunker.py
│   ├── test_embedding.py
│   ├── test_retriever.py
│   └── test_vector_store.py
├── data/                  # Local PDFs and ChromaDB data (not tracked)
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

**macOS / Linux**

```bash
source .venv/bin/activate
```

**Windows PowerShell**

```powershell
.venv\\Scripts\\Activate.ps1
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Add a sample PDF

Create the local input directory and place a text-based PDF at:

```text
data/raw/equitylens_sample.pdf
```

The `data/` directory is local working data and is intentionally excluded from version control.

### 5. Run PDF text extraction

```bash
python main.py
```

The current entry point loads the sample PDF and prints the extracted text page by page.

## Working with the modules

The repository currently exposes separate components:

- **PDF loading:** `ingestion.pdf_loader.load_pdf`
- **Text chunking:** `ingestion.text_chunker.chunk_pages`
- **Embedding generation:** `storage.embedding_model.generate_embedding`
- **Vector persistence:** `storage.vector_store.store_chunks`
- **Semantic retrieval:** `retrieval.retriever.search_documents`

### Retrieval example

After documents have been added to the local ChromaDB collection:

```python
from retrieval.retriever import search_documents

results = search_documents(
    query="How did the company's revenue perform?",
    top_k=3,
    company="Sample Technology Services Ltd.",
    financial_year="FY2025",
)

for result in results:
    print("Text:", result["text"])
    print("Metadata:", result["metadata"])
    print("Distance:", result["distance"])
```

The company and financial-year filters are optional. The collection is stored locally at `data/chroma_db/`.

## Test and example scripts

The files under `tests/` are currently executable scripts that exercise individual components. They are not yet structured as an automated `pytest` test suite.

Run them from the repository root:

```bash
python -m tests.test_chunker
python -m tests.test_embedding
python -m tests.test_vector_store
python -m tests.test_retriever
```

The PDF-dependent scripts require the sample file at `data/raw/equitylens_sample.pdf`. Run the vector-store script before the retrieval script if you want to query the sample document. The embedding model may download its model files on first use.

## Data handling

The repository's `.gitignore` excludes local and sensitive artifacts, including:

- Environment files such as `.env` and `key.env`
- Python virtual environments and cache files
- Raw PDFs under `data/raw/`
- The persistent ChromaDB database under `data/chroma_db/`

Never commit API keys, credentials, private financial documents, or generated local databases.

## Current scope and limitations

- The current `main.py` demonstrates PDF text extraction; it does not yet run the complete ingestion pipeline.
- Ingestion, embedding, storage, and retrieval are available as separate modules and scripts.
- A user interface, public API, and deployment workflow are not currently included.
- Retrieval requires documents to be ingested into the local vector collection first.
- Results are retrieved document passages, not independently verified financial conclusions or investment recommendations.

## Potential next steps

- Add a single repeatable command for end-to-end document ingestion.
- Convert the example scripts into isolated automated tests with fixtures.
- Add validation for document metadata and duplicate ingestion.
- Evaluate retrieval quality using representative financial questions.
- Build an application/API layer around the retrieval pipeline.

## Author

**Sai Sailesh**  
[GitHub: @sailesh1717v](https://github.com/sailesh1717v)

---

*EquityLens AI is a software-development project. Verify financial information against original company filings and reports.*
