# EquityLens AI

An AI-assisted document intelligence project for exploring and retrieving information from Indian equity-market financial documents.

EquityLens AI is being developed as a document-processing and semantic-search pipeline. It currently supports PDF text extraction, OCR for PNG/JPEG images, token-based chunking, semantic embeddings, duplicate-document detection, persistent vector storage, and metadata-filtered retrieval.

> **Project status:** Early development. The repository contains ingestion and retrieval components with a command-line workflow. It is not a deployed financial-analysis platform or investment-advisory product.

## Features

- **File validation:** Identifies supported PDF, PNG, and JPEG files using file signatures.
- **PDF extraction:** Extracts text page by page using PyMuPDF.
- **Image OCR:** Extracts text from images using Pillow and Tesseract through pytesseract.
- **Text chunking:** Splits extracted text into overlapping token-based chunks using tiktoken.
- **Semantic embeddings:** Generates vectors with the `all-MiniLM-L6-v2` Sentence Transformers model.
- **Duplicate detection:** Uses a normalized SHA-256 content hash to skip documents with matching extracted text.
- **Vector storage:** Persists chunks and metadata in ChromaDB.
- **Semantic retrieval:** Searches relevant passages with optional company and financial-year filters.

## Technology stack

| Component | Technology | Purpose |
|---|---|---|
| Language | Python | Application logic |
| PDF processing | PyMuPDF | Page-level PDF text extraction |
| Image processing | Pillow | Image loading and conversion |
| OCR | Tesseract + pytesseract | Text extraction from images |
| Tokenization | tiktoken | Token-based text chunking |
| Embeddings | Sentence Transformers | Semantic vector generation |
| Embedding model | `all-MiniLM-L6-v2` | Text and query embeddings |
| Vector database | ChromaDB | Persistent storage and similarity search |

## Architecture

```text
                PDF / PNG / JPEG
                       |
                       v
                File validation
                       |
             +---------+---------+
             |                   |
             v                   v
        PDF extraction        Image OCR
         (PyMuPDF)       (Pillow + Tesseract)
             |                   |
             +---------+---------+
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
             Duplicate content check
                 (SHA-256)
                       |
                       v
                 ChromaDB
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
│   ├── document_validator.py
│   ├── image_loader.py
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
│   ├── test_document_validator.py
│   ├── test_embedding.py
│   ├── test_retriever.py
│   └── test_vector_store.py
├── data/                  # Local input files and ChromaDB data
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

### 3. Install Python dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Install the Tesseract OCR engine

The Python package `pytesseract` is a wrapper; the Tesseract executable must also be installed and available on your system PATH.

- **macOS:** `brew install tesseract`
- **Ubuntu/Debian:** `sudo apt install tesseract-ocr`
- **Windows:** Install Tesseract OCR and ensure its installation directory is available on PATH.

Verify the installation:

```bash
tesseract --version
```

See the [pytesseract installation notes](https://pypi.org/project/pytesseract/) for platform-specific details.

### 5. Add a document

Place your PDF, PNG, or JPEG file in `data/raw/`. This directory is excluded from Git so local financial documents are not committed.

### 6. Run the application

Pass the document path as an argument:

```bash
python main.py data/raw/your_report.pdf
```

For an image:

```bash
python main.py data/raw/your_report.png
```

If no path is supplied, the application looks for `data/raw/financial_report_fixed.png`.

The current command-line workflow validates the file, extracts text, chunks it, generates embeddings, stores the chunks (skipping matching document content), and prompts for a question.

**Current metadata note:** Company and financial-year metadata are placeholders in `main.py`. Update these values before processing documents from another company or financial year.

## Using semantic retrieval

After documents have been ingested into the local ChromaDB collection, you can call the retrieval module directly:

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

The company and financial-year filters are optional. The local ChromaDB database is stored under `data/chroma_db/`.

## Tests and example scripts

The document-validator and vector-store modules contain `unittest` test cases. Run them individually:

```bash
python -m unittest tests.test_document_validator
python -m unittest tests.test_vector_store
```

The other files in `tests/` are currently executable component examples and depend on the relevant local data or model/database setup:

```bash
python -m tests.test_chunker
python -m tests.test_embedding
python -m tests.test_retriever
```

The embedding model may download its model files on first use. The vector-store tests use the local ChromaDB collection.

## Data handling

The repository's `.gitignore` excludes local and sensitive artifacts, including:

- Environment files such as `.env` and `key.env`
- Python virtual environments and cache files
- Raw input files under `data/raw/`
- The persistent ChromaDB database under `data/chroma_db/`

Do not commit API keys, credentials, private financial documents, or generated local databases.

## Current scope and limitations

- The command-line workflow extracts and indexes document text and retrieves relevant passages; it does not generate natural-language financial conclusions.
- Company and financial-year metadata are currently hard-coded placeholders in `main.py`.
- Image OCR quality depends on image clarity and the installed Tesseract language data.
- Duplicate detection is based on normalized extracted text; documents with different OCR or extraction output may not be recognized as duplicates.
- The project does not currently include a web interface, public API, deployment workflow, or automated evaluation of retrieval quality.
- Retrieved passages should be checked against original company filings. They are not investment recommendations.

## Potential next steps

- Accept company and financial-year metadata as command-line inputs.
- Add more isolated tests for OCR, chunking, retrieval, and end-to-end ingestion.
- Add support for scanned PDFs and multi-page OCR.
- Evaluate retrieval quality using representative financial questions.
- Build an application/API layer around the ingestion and retrieval pipeline.

## Author

**Sai Sailesh**  
[GitHub: @sailesh1717v](https://github.com/sailesh1717v)

---

*EquityLens AI is a software-development project. Verify financial information against original company filings and reports.*
