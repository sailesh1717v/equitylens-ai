# EquityLens AI

**A document-ingestion and semantic-retrieval pipeline for financial reports.**

EquityLens AI processes financial documents, extracts and organizes their text, stores searchable representations, and retrieves relevant passages in response to natural-language questions. The current implementation is a Python command-line application focused on Indian equity-market documents.

> **Development status:** Active development. The repository currently provides a local ingestion and retrieval workflow; it is not a deployed financial-analysis service and does not generate investment recommendations.

## What it does

Given a supported PDF or image, EquityLens AI:

1. Checks the file signature to identify supported input formats.
2. Extracts text from PDF pages or runs OCR on standalone images.
3. Uses OCR as a fallback for PDF pages that contain no selectable text.
4. Checks extracted text for financial-reporting indicators and rejects documents that do not meet its heuristic threshold.
5. Classifies the document using text patterns, for example as an annual report, quarterly results, investor presentation, or financial report.
6. Detects the company name and financial year where possible, and asks for missing metadata.
7. Splits the extracted text into overlapping token-based chunks.
8. Generates semantic embeddings and stores the chunks with metadata in ChromaDB.
9. Retrieves relevant passages using semantic similarity, with optional company and financial-year filters.

## Key capabilities

| Area | Current implementation |
|---|---|
| Input validation | Detects PDF, PNG, and JPEG file signatures |
| PDF text extraction | PyMuPDF |
| Scanned PDF pages | OCR fallback for pages with no selectable text |
| Image text extraction | Pillow and Tesseract via pytesseract |
| Financial-content validation | Keyword groups covering statements, metrics, and business reporting |
| Document classification | Pattern-based classification using the opening page first, then full-document text |
| Metadata extraction | Heuristic company-name and financial-year detection, with manual input fallback |
| Chunking | Token-based chunks using the `cl100k_base` encoding, with configurable overlap |
| Embeddings | Sentence Transformers with `all-MiniLM-L6-v2` |
| Duplicate handling | Normalized SHA-256 hash of extracted document text |
| Vector storage | Persistent ChromaDB collection |
| Retrieval | Semantic search with optional company and financial-year filters |

## Architecture

```text
                  PDF / PNG / JPEG
                         |
                         v
                   File validation
                         |
                +--------+--------+
                |                 |
                v                 v
           PDF extraction      Image OCR
             (PyMuPDF)       (Pillow + Tesseract)
                |
        No selectable text?
                |
          OCR fallback
       (scanned PDF pages)
                |
                +--------+--------+
                         |
                         v
              Financial-content check
                         |
                         v
                Document classification
                         |
                         v
              Company / year detection
                  (manual fallback)
                         |
                         v
                  Token chunking
                         |
                         v
                Embedding generation
                         |
                         v
             Duplicate-content handling
                         |
                         v
                     ChromaDB
                         |
                         v
               Semantic passage retrieval
                (metadata filters)
```

## Technology stack

| Technology | Role |
|---|---|
| Python | Application logic |
| PyMuPDF | PDF text extraction and scanned-page OCR integration |
| Pillow | Image loading and conversion |
| Tesseract OCR | OCR engine for scanned pages and standalone images |
| pytesseract | Python interface to Tesseract |
| tiktoken | Tokenization and text chunking |
| Sentence Transformers | Semantic embedding generation |
| `all-MiniLM-L6-v2` | Embedding model |
| ChromaDB | Persistent vector storage and similarity search |

## Repository structure

```text
equitylens-ai/
├── ingestion/
│   ├── __init__.py
│   ├── document_classifier.py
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
│   ├── test_document_classifier.py
│   ├── test_document_validator.py
│   ├── test_embedding.py
│   ├── test_financial_content_validator.py
│   ├── test_metadata_extractor.py
│   ├── test_pdf_loader.py
│   ├── test_retriever.py
│   └── test_vector_store.py
├── data/                  # Local input documents and ChromaDB data
├── .gitignore
├── main.py
└── requirements.txt
```

## Getting started

### Prerequisites

- Python and pip
- Tesseract OCR installed on the system and available on `PATH`
- Git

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

### 4. Install Tesseract OCR

`pytesseract` is a Python wrapper; it does not install the Tesseract OCR executable. Install Tesseract separately:

- **macOS:** `brew install tesseract`
- **Ubuntu / Debian:** `sudo apt install tesseract-ocr`
- **Windows:** Install Tesseract OCR and add its installation directory to `PATH`.

Verify that the executable is available:

```bash
tesseract --version
```

PyMuPDF's OCR fallback also depends on Tesseract and the relevant language data being installed.

### 5. Add a document

Place a PDF, PNG, or JPEG file in `data/raw/`. The directory is ignored by Git, so local source documents are not included in repository commits.

### 6. Run EquityLens AI

From the repository root:

```bash
python main.py
```

The command-line workflow will ask for the document path. After processing, it asks for a question about the indexed document and displays the most relevant retrieved passage, including its company, financial year, source document, page number, and retrieval distance.

## Example retrieval

After documents have been indexed, the retrieval function can also be called from Python:

```python
from retrieval.retriever import search_documents

results = search_documents(
    query="How did revenue perform?",
    top_k=3,
    company="Infosys Limited",
    financial_year="FY2025",
)

for result in results:
    print("Passage:", result["text"])
    print("Metadata:", result["metadata"])
    print("Distance:", result["distance"])
```

The `company` and `financial_year` arguments are optional. The current command-line workflow uses a top-one retrieval setting; the retrieval function itself defaults to three results.

## Testing

The repository contains both automated `unittest` modules and component demonstration scripts. Run the automated test modules individually:

```bash
python -m unittest tests.test_document_validator
python -m unittest tests.test_financial_content_validator
python -m unittest tests.test_document_classifier
python -m unittest tests.test_metadata_extractor
python -m unittest tests.test_pdf_loader
python -m unittest tests.test_vector_store
```

The vector-store tests use ChromaDB and generate embeddings, so they require the Python dependencies and may download the embedding model on first use. The PDF-loader tests mock the PDF/OCR interfaces; they do not replace testing with representative scanned documents on a machine with Tesseract installed.

The following files are currently component examples rather than isolated automated test suites:

```bash
python -m tests.test_chunker
python -m tests.test_embedding
python -m tests.test_retriever
```

The examples may depend on a local sample PDF, an initialized vector database, or a downloaded embedding model. They are not included in the automated test commands above.

## Data and local storage

- Input documents are expected under `data/raw/`.
- ChromaDB persists its local collection under `data/chroma_db/`.
- Both directories are excluded by `.gitignore`.
- The application does not require API keys for the current local workflow.

Do not commit private financial documents, credentials, environment files, virtual environments, or generated vector-database files.

## Current limitations

- **Heuristic validation:** Financial-content validation checks for keyword indicators. It is a lightweight filter, not a guarantee that a document is a genuine or complete financial report.
- **Heuristic classification:** Document type is inferred from text patterns. Unusual layouts or wording may result in an incorrect or unknown classification.
- **Metadata extraction:** Company and financial-year detection is pattern-based. Review detected values and provide manual input when prompted.
- **OCR coverage:** Scanned PDF pages with no selectable text use OCR. Pages that contain some selectable text alongside image-only regions are not currently guaranteed to have those image regions OCR-processed.
- **OCR quality:** Results depend on scan quality, language data, and the Tesseract installation. OCR is slower than extracting native PDF text.
- **Duplicate detection:** Matching is based on normalized extracted text. Different OCR output can cause visually identical documents to produce different hashes.
- **Retrieval scope:** The system retrieves source passages; it does not independently verify claims, calculate financial ratios from structured statements, or provide buy/sell recommendations.
- **Application scope:** The current interface is command-line based. A web interface, public API, deployment setup, and systematic retrieval-quality evaluation are not yet included.

## Development roadmap

Potential areas for further development:

- Convert the remaining component examples into isolated automated tests.
- Add end-to-end tests using representative digital and scanned financial reports.
- Improve company, financial-year, and document-type extraction across different report layouts.
- Add structured extraction and validation for financial statements and key metrics.
- Evaluate retrieval quality with a curated set of financial questions and expected source passages.
- Introduce an application/API layer when the ingestion and retrieval pipeline is stable.

## Author

**Sai Sailesh**  
[GitHub](https://github.com/sailesh1717v)

---

*EquityLens AI is a software-development project, not investment advice. Always verify financial information against the original company filings.*
