# EquityLens AI

An AI-assisted document intelligence project for exploring and retrieving information from Indian equity-market financial documents.

EquityLens AI is being developed as a document-processing and semantic-search pipeline. It supports PDF text extraction with OCR fallback for scanned pages, OCR for PNG/JPEG images, automatic company and financial-year metadata detection with manual fallback, token-based chunking, semantic embeddings, duplicate-document detection, persistent vector storage, and metadata-filtered retrieval.

> **Project status:** Early development. The repository contains a command-line ingestion and retrieval workflow. It is not a deployed financial-analysis platform or investment-advisory product.

## Features

- **File validation:** Identifies supported PDF, PNG, and JPEG files using file signatures.
- **PDF extraction:** Extracts selectable text with PyMuPDF and uses OCR on pages without extractable text.
- **Image OCR:** Extracts text from PNG/JPEG images using Pillow and Tesseract through pytesseract.
- **Metadata detection:** Attempts to identify the company name and financial year from document text; prompts for missing values.
- **Text chunking:** Splits extracted text into overlapping token-based chunks using tiktoken.
- **Semantic embeddings:** Generates vectors with the `all-MiniLM-L6-v2` Sentence Transformers model.
- **Duplicate detection:** Uses a normalized SHA-256 content hash to skip documents with matching extracted text.
- **Vector storage:** Persists chunks and metadata in ChromaDB.
- **Semantic retrieval:** Searches relevant passages with optional company and financial-year filters.

## Technology stack

| Component | Technology | Purpose |
|---|---|---|
| Language | Python | Application logic |
| PDF processing | PyMuPDF | PDF text extraction, page rendering and OCR |
| Image processing | Pillow | Image loading and conversion |
| Image OCR | Tesseract + pytesseract | Text extraction from standalone images |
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
               |
        No selectable text?
               |
          OCR fallback
        (PyMuPDF + Tesseract)
               |
               +---------+---------+
                         |
                         v
                 Metadata detection
              (company + financial year)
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
│   ├── metadata_extractor.py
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
│   ├── test_metadata_extractor.py
│   ├── test_pdf_loader.py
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

The Python package `pytesseract` is a wrapper; the Tesseract executable must also be installed and available on your system PATH. PyMuPDF's scanned-PDF OCR also requires Tesseract and its language data.

- **macOS:** `brew install tesseract`
- **Ubuntu/Debian:** `sudo apt install tesseract-ocr`
- **Windows:** Install Tesseract OCR and ensure its installation directory is available on PATH.

Verify the installation:

```bash
tesseract --version
```

### 5. Add a document

Place your PDF, PNG, or JPEG file in `data/raw/`. This directory is excluded from Git so local financial documents are not committed.

### 6. Run the application

Start the command-line workflow:

```bash
python main.py
```

Enter the path to your PDF or image when prompted. The application validates the file, extracts text (using OCR for scanned PDF pages and standalone images), attempts to detect the company and financial year, asks for missing metadata, indexes the content, and prompts for a question.

## Metadata detection

The `ingestion.metadata_extractor` module provides:

- `detect_company(pages)`
- `detect_financial_year(pages)`

These functions use text-pattern heuristics, not a guaranteed company/entity recognition model. If the report format does not match the supported patterns, `main.py` asks the user to enter the missing metadata. Always verify detected values before relying on them.

## Using semantic retrieval

After documents have been ingested into the local ChromaDB collection, you can call the retrieval module directly:

```python
from retrieval.retriever import search_documents

results = search_documents(
    query="How did the company's revenue perform?",
    top_k=3,
    company="Infosys Limited",
    financial_year="FY2025",
)

for result in results:
    print("Text:", result["text"])
    print("Metadata:", result["metadata"])
    print("Distance:", result["distance"])
```

The company and financial-year filters are optional. The local ChromaDB database is stored under `data/chroma_db/`.

## Automated tests and example scripts

The following modules contain `unittest` test cases:

```bash
python -m unittest tests.test_document_validator
python -m unittest tests.test_metadata_extractor
python -m unittest tests.test_pdf_loader
python -m unittest tests.test_vector_store
```

The remaining files in `tests/` are currently executable component examples rather than isolated automated tests:

```bash
python -m tests.test_chunker
python -m tests.test_embedding
python -m tests.test_retriever
```

Some examples require a local sample PDF or an initialized ChromaDB collection. The embedding model may download its model files on first use. OCR tests that invoke the actual OCR engine require Tesseract; the PDF loader tests use mocks for the OCR branch.

## Data handling

The repository's `.gitignore` excludes local and sensitive artifacts, including:

- Environment files such as `.env` and `key.env`
- Python virtual environments and cache files
- Raw input files under `data/raw/`
- The persistent ChromaDB database under `data/chroma_db/`

Do not commit API keys, credentials, private financial documents, or generated local databases.

## Current scope and limitations

- Company and financial-year detection is heuristic and may fail on unfamiliar report layouts; manual input is used when values are not detected.
- OCR accuracy depends on scan quality, language data, and Tesseract installation. OCR is slower than native PDF text extraction.
- Duplicate detection is based on normalized extracted text; different OCR output can prevent matching otherwise identical documents.
- The command-line workflow retrieves relevant passages; it does not independently verify facts or generate investment recommendations.
- The project does not currently include a web interface, public API, deployment workflow, or automated retrieval-quality evaluation.
- Not every script under `tests/` has been converted into an isolated automated test yet.

## Potential next steps

- Convert the remaining component examples into isolated automated tests.
- Add OCR tests using representative scanned-PDF fixtures.
- Improve metadata detection for different annual-report formats and validate user-confirmed metadata.
- Evaluate retrieval quality using representative financial questions.
- Build an application/API layer around the ingestion and retrieval pipeline.

## Author

**Sai Sailesh**  
[GitHub: @sailesh1717v](https://github.com/sailesh1717v)

---

*EquityLens AI is a software-development project. Verify financial information against original company filings and reports.*
