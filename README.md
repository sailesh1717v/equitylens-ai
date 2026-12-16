# EquityLens AI

**An evidence-grounded financial document research and question-answering system.**

EquityLens AI is a Python-based financial document intelligence project designed to help users explore company reports through natural-language questions. It combines document ingestion, OCR, metadata extraction, semantic and keyword retrieval, result reranking, and LLM-based answer generation with source references.

The current application runs locally through a command-line interface and is focused on financial documents relevant to Indian equity markets.

> **Project status:** Active development. The repository contains a local end-to-end document question-answering workflow. It is not a deployed financial-data platform, and its output should not be treated as investment advice.

## Overview

EquityLens AI follows a retrieval-augmented generation (RAG) workflow:

1. **Ingest** PDF reports and supported image files.
2. **Extract** document text using native PDF extraction or OCR.
3. **Validate and classify** the extracted content using financial-reporting indicators and document patterns.
4. **Identify metadata** such as company, financial year, and document type.
5. **Chunk and embed** the extracted text for retrieval.
6. **Retrieve evidence** using both keyword-based and vector-based search.
7. **Fuse and rerank** candidate passages to improve relevance.
8. **Generate an answer** from retrieved document context using an LLM.
9. **Attach source references** containing document names and page numbers where supporting evidence is identified.

## Features

### Document ingestion and processing

- Validates file signatures for PDF, PNG, and JPEG inputs.
- Extracts selectable PDF text with PyMuPDF.
- Uses OCR as a fallback for PDF pages without selectable text.
- Extracts text from standalone images using Pillow and Tesseract OCR.
- Checks extracted content for financial-reporting indicators before indexing.
- Classifies documents into categories such as annual reports, quarterly results, investor presentations, financial analysis, and financial reports.
- Detects company names and financial years using text-pattern heuristics, with manual input when metadata is missing.
- Splits text into overlapping token-based chunks and preserves document metadata.

### Retrieval and ranking

- **Dense retrieval:** Generates embeddings with Sentence Transformers and searches the persistent ChromaDB collection.
- **Keyword retrieval:** Uses BM25 to find passages with matching financial terminology.
- **Query expansion:** Adds configured financial synonyms to improve keyword and semantic search coverage.
- **Hybrid retrieval:** Combines BM25 and vector rankings using Reciprocal Rank Fusion (RRF).
- **Cross-encoder reranking:** Reorders the fused candidate passages using a Cross-Encoder relevance model.
- **Metadata filtering:** Supports company and financial-year filters during retrieval.

### Answer generation and evidence references

- Builds a structured context from the retrieved passages, including company, document, page, and metadata year.
- Sends the question and retrieved context to a Groq-hosted LLM.
- Uses a constrained prompt that instructs the model to rely on supplied document evidence, preserve financial periods and units, and avoid unsupported figures.
- Handles insufficient-evidence responses rather than intentionally filling gaps with unsupported information.
- Extracts and formats source references from retrieved passages using document names and page numbers.

### Storage and duplicate handling

- Generates document embeddings with `all-MiniLM-L6-v2`.
- Stores chunk text, embeddings, and metadata in a persistent ChromaDB collection.
- Uses normalized extracted text and SHA-256 hashing for duplicate-content checks.
- Stores company, financial year, document type, document name, page number, and document hash as metadata.

## System architecture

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
        Scanned page fallback OCR
                |
                +--------+--------+
                         |
                         v
             Financial-content validation
                         |
                         v
                Document classification
                         |
                         v
              Company / year extraction
                  (manual fallback)
                         |
                         v
                   Text chunking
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
               User natural-language query
                         |
                         v
                   Query expansion
                         |
                +--------+--------+
                |                 |
                v                 v
             BM25 search      Vector search
                |                 |
                +--------+--------+
                         |
                         v
               Reciprocal Rank Fusion
                         |
                         v
                Cross-Encoder reranking
                         |
                         v
               Retrieved evidence context
                         |
                         v
                 Groq-hosted LLM
                         |
                         v
             Answer + source references
```

## Technology stack

| Technology | Purpose |
|---|---|
| Python | Core application logic |
| PyMuPDF | PDF text extraction and OCR integration |
| Pillow | Image loading and conversion |
| Tesseract OCR | Text extraction from scanned content |
| pytesseract | Python interface to Tesseract |
| tiktoken | Tokenization and chunking |
| Sentence Transformers | Dense embedding and Cross-Encoder models |
| `all-MiniLM-L6-v2` | Dense embedding model |
| `cross-encoder/ms-marco-MiniLM-L-6-v2` | Candidate passage reranking |
| ChromaDB | Persistent vector database |
| rank-bm25 | Keyword-based retrieval |
| Groq API | LLM inference |
| python-dotenv | Loading local environment configuration |
| pytest | Automated tests |

## Repository structure

```text
equitylens-ai/
├── evaluation/
│   └── evaluate_retrieval.py
├── generation/
│   ├── answer_generator.py
│   ├── citation_manager.py
│   ├── context_builder.py
│   ├── llm_client.py
│   └── prompt_builder.py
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
│   ├── bm25_retriever.py
│   ├── hybrid_retriever.py
│   ├── query_rewriter.py
│   ├── reranker.py
│   └── retriever.py
├── storage/
│   ├── __init__.py
│   ├── embedding_model.py
│   └── vector_store.py
├── tests/
│   ├── test_answer_generator.py
│   ├── test_bm25_retriever.py
│   ├── test_chunker.py
│   ├── test_document_classifier.py
│   ├── test_document_validator.py
│   ├── test_embedding.py
│   ├── test_financial_content_validator.py
│   ├── test_hybrid_retriever.py
│   ├── test_metadata_extractor.py
│   ├── test_pdf_loader.py
│   ├── test_query_rewriter.py
│   ├── test_reranker.py
│   ├── test_retriever.py
│   └── test_vector_store.py
├── .gitignore
├── main.py
└── requirements.txt
```

## Getting started

### Prerequisites

- Python 3.10 or later recommended.
- Git and pip.
- Tesseract OCR installed and available on your system `PATH`.
- A Groq API key for LLM answer generation.
- Internet access for API requests and first-time model downloads.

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

The `pytesseract` package is a Python wrapper; it does not install the OCR engine itself.

- **macOS:** `brew install tesseract`
- **Ubuntu / Debian:** `sudo apt install tesseract-ocr`
- **Windows:** Install Tesseract OCR and add its installation directory to `PATH`.

Verify the installation:

```bash
tesseract --version
```

PyMuPDF's scanned-page OCR also requires Tesseract and the relevant language data.

### 5. Configure the Groq API key

The current LLM client loads a file named `key.env` from the repository root. Create that file with:

```env
GROQ_API_KEY=your_groq_api_key
```

Keep this key private. The repository's `.gitignore` excludes `key.env`; never commit API credentials.

### 6. Add a financial document

Place a supported PDF, PNG, or JPEG file in `data/raw/`. The directory is intended for local documents and is excluded from Git.

### 7. Run the application

From the repository root:

```bash
python main.py
```

Enter the document path when prompted. The application processes and indexes the document, then asks a question about its contents. The current workflow performs hybrid retrieval, reranks the retrieved passages, and passes the selected evidence to the answer-generation module.

## Example questions

Once a document has been ingested, you can ask questions such as:

- What was the company's revenue for the reported financial year?
- What was operating profit for the quarter ended September 2025?
- What were cash and cash equivalents as of the reporting date?
- What was the reported earnings per share?

Answers depend on the contents and quality of the ingested documents. Always check the cited source document and page before relying on a figure.

## Retrieval evaluation

The repository includes `evaluation/evaluate_retrieval.py`, which compares:

- BM25 keyword retrieval
- Dense vector retrieval
- Hybrid retrieval using Reciprocal Rank Fusion
- Hybrid retrieval followed by Cross-Encoder reranking

The evaluation script reports page-level Recall@5 and Mean Reciprocal Rank (MRR) against a small, manually specified question-and-expected-page dataset. It uses a configured company and financial-year filter, so the corresponding documents must already be present in the local ChromaDB collection.

The repository includes the evaluation implementation, but no benchmark scores are claimed here. Results should be generated and reviewed on the intended document collection before drawing conclusions about retrieval quality.

## Tests

Run the test suite from the repository root:

```bash
pytest -q
```

Some tests and modules initialize local vector storage or download Sentence Transformers models. LLM integration tests mock the response-generation call; they do not validate live Groq API availability or model output. For a complete local check, configure the required dependencies, Tesseract, and Groq key, then test with representative digital and scanned financial documents.

## Data handling

- `key.env` stores the local Groq API key and is excluded from Git.
- `data/raw/` is intended for local input documents and is excluded from Git.
- `data/chroma_db/` stores the local ChromaDB database and is excluded from Git.
- Model files and Python virtual environments should remain outside version control.

Do not commit API keys, private financial documents, generated vector databases, or other sensitive local artifacts.

## Current limitations

- **Heuristic document checks:** Financial-content validation and document classification are pattern-based. They can misclassify unfamiliar or unusual reports.
- **Metadata extraction:** Company and financial-year detection is heuristic. Detected metadata should be checked, and missing values must be supplied manually.
- **OCR coverage:** PDF pages without selectable text use OCR. Mixed pages containing both selectable text and image-only regions are not guaranteed to have every image region OCR-processed.
- **OCR quality:** Accuracy depends on scan quality, language data, and Tesseract configuration.
- **Query expansion:** Financial synonym expansion uses a predefined vocabulary and may not cover every accounting term or company-specific expression.
- **Citation matching:** Source references are selected by matching terms and numeric figures between the generated answer and retrieved passages. This is a lightweight heuristic, not a formal claim-level entailment or citation-verification system.
- **LLM grounding:** The prompt instructs the model to use only retrieved evidence and report insufficient evidence when necessary, but generated answers still require human verification.
- **Evaluation scope:** The current retrieval evaluation uses a small manually curated page-level dataset; it is not a comprehensive benchmark.
- **Product scope:** The current interface is command-line based. A web interface, public API, deployment pipeline, structured financial-statement extraction, and investment recommendation engine are not part of the current implementation.

## Potential next steps

- Strengthen citation verification so each factual claim is checked against its cited passage.
- Expand the evaluation dataset and report repeatable retrieval metrics across multiple companies and reporting periods.
- Add end-to-end tests using representative annual reports, quarterly filings, and scanned documents.
- Improve metadata extraction and financial-period understanding across varied report formats.
- Add structured extraction and validation for financial statements, ratios, and key metrics.
- Build a user interface or API after the ingestion, retrieval, and evidence-validation layers are robust.

## Author

**Sai Sailesh**  
[GitHub](https://github.com/sailesh1717v)

---

*EquityLens AI is a software-development project for financial-document research. It is not investment advice. Verify important figures and conclusions against original company filings.*
