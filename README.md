# EquityLens AI

**Financial research and intelligence for Indian equity markets.**

EquityLens AI is a Python-based financial research application that combines market-data analysis with document-grounded company research. It brings together two complementary workflows: quantitative analysis of company financials retrieved from Yahoo Finance, and retrieval-augmented analysis of uploaded financial reports.

The goal is to make company research more structured and traceable by combining financial metrics, transparent scoring logic, hybrid document retrieval, and evidence validation.

> **Development status:** Active development. The current application is a local command-line prototype. It is not a deployed financial platform and does not generate buy/sell recommendations.

## Core capabilities

### 1. Company financial research

Enter a supported market ticker (for example, `INFY.NS`) to retrieve company information, historical prices, and annual or quarterly financial statements through Yahoo Finance using `yfinance`.

The financial analysis pipeline includes:

- **Financial data normalization:** Converts provider statement rows into a standardized metric / reporting-period format while retaining source metric names, currency, statement type, frequency, and source metadata.
- **Data validation:** Checks financial statement structure and values before analysis.
- **Growth analysis:** Calculates year-over-year growth for annual data and quarter-over-quarter / year-over-year growth for quarterly data, where comparable periods are available.
- **Profitability analysis:** Computes available profitability measures from reported financial metrics.
- **Financial health analysis:** Calculates indicators such as ROE, ROCE, debt-to-equity, current ratio, and quick ratio when the required inputs exist.
- **Balance-sheet analysis:** Derives available balance-sheet ratios.
- **Cash-flow analysis:** Examines operating cash flow, capital expenditure, free cash flow, and cash conversion where source data permits.
- **Financial performance score:** Produces a weighted score across growth, profitability, returns, leverage, liquidity, and cash-flow categories. Missing metrics are excluded and data coverage is reported separately.
- **Score interpretation:** Provides a descriptive classification and highlights stronger or weaker categories, with coverage warnings.

The score is a rules-based summary of available financial fundamentals. It is not a valuation model, prediction, or investment recommendation. Data availability and provider definitions can vary by ticker and reporting period.

### 2. Financial document research (RAG)

Upload a financial PDF or supported image to build a searchable local document collection and ask natural-language questions about its contents.

**Ingestion and processing**
- Checks file signatures for PDF, PNG, and JPEG.
- Extracts selectable PDF text with PyMuPDF.
- Uses Tesseract OCR for scanned PDF pages without selectable text and for standalone images.
- Applies heuristic financial-content checks and document classification.
- Detects company and financial-year metadata using text patterns, with manual input when detection is unavailable.
- Creates overlapping token-based chunks and retains document metadata.

**Hybrid retrieval**
- Generates dense embeddings with Sentence Transformers (`all-MiniLM-L6-v2`).
- Stores chunks and metadata in persistent ChromaDB.
- Retrieves candidates with both vector similarity and BM25 keyword search.
- Expands selected financial terms using a configured synonym vocabulary.
- Combines rankings using Reciprocal Rank Fusion (RRF).
- Uses a Cross-Encoder (`cross-encoder/ms-marco-MiniLM-L-6-v2`) to rerank candidate passages.
- Supports company and financial-year filters.

**Answer generation**
- Builds context from retrieved passages, including document name, page, company, and metadata.
- Uses a Groq-hosted LLM (default model: `openai/gpt-oss-120b`) to generate answers from the supplied evidence.
- Prompts the model to preserve financial periods and units, avoid unsupported figures, and state when evidence is insufficient.
- Adds source references containing document names and page numbers.

### 3. Company business intelligence from uploaded reports

The business research workflow runs a set of targeted retrieval queries over indexed company documents to identify:

- Business overview and operating model
- Products and services
- Business segments
- Competitive advantages and market positioning
- Disclosed business risks
- Revenue sources

The extracted response is parsed into structured fields. An evidence-validation layer checks extracted evidence against retrieved document passages, and the workflow returns source references. This feature depends on the quality and coverage of the reports uploaded to the local document store; it does not independently verify every statement against external filings.

### 4. Company intelligence profile

The company profile module combines provider-supplied company information with the financial analysis outputs. The current profile includes company name, ticker, sector, industry, country, website and currency, together with financial score interpretation and available growth, profitability, balance-sheet, health, and cash-flow analysis.

## Application workflow

Run the program and select one of the two top-level workflows:

| Option | Workflow | Input | Output |
|---|---|---|---|
| 1 | Document Research | PDF or image, then a question | Retrieved evidence, generated answer, document/page references |
| 2 | Company Financial Research | Market ticker and annual/quarterly frequency | Company profile, historical prices, financial statements, analysis, score, and document-based business intelligence |

The company research workflow also asks for a company name and optional financial year when searching the uploaded report collection for business intelligence.

## Architecture

```text
                         EQUITYLENS AI
                               |
                    Command-line application
                               |
                 +-------------+-------------+
                 |                           |
                 v                           v
        DOCUMENT RESEARCH          COMPANY FINANCIAL RESEARCH
                 |                           |
          PDF / PNG / JPEG             Ticker + frequency
                 |                           |
          File validation              Yahoo Finance / yfinance
                 |                           |
        Text extraction / OCR          Company profile + OHLCV
                 |                     Income / balance / cash flow
       Financial-content checks                 |
                 |                     Financial data normalization
        Document classification                 |
                 |                     Data validation
       Company / year metadata                  |
                 |                     +---------+---------+
           Token chunking                       |
                 |                     Growth / profitability /
        Embeddings + ChromaDB          health / balance sheet /
                 |                     cash-flow analysis
          User question                         |
                 |                     Weighted financial score
        Query expansion                         |
                 |                     Company intelligence profile
          +------+------+
          |             |
         BM25       Vector search
          |             |
          +------+------+
                 |
        Reciprocal Rank Fusion
                 |
         Cross-Encoder reranking
                 |
         Retrieved report evidence
                 |
           Groq-hosted LLM
                 |
        Answer + source references
                 |
                 +---- Business intelligence extraction
                       + evidence validation
                       + report/page references
```

## Technology stack

| Area | Technologies |
|---|---|
| Core language | Python |
| Market data | yfinance, Yahoo Finance |
| Data processing | pandas |
| Financial analysis | Custom Python analysis modules |
| PDF processing | PyMuPDF |
| Image processing / OCR | Pillow, pytesseract, Tesseract OCR |
| Tokenization | tiktoken |
| Embeddings | Sentence Transformers, `all-MiniLM-L6-v2` |
| Vector database | ChromaDB |
| Keyword retrieval | rank-bm25 |
| Hybrid ranking | Reciprocal Rank Fusion |
| Reranking | Sentence Transformers Cross-Encoder |
| LLM inference | Groq API, `openai/gpt-oss-120b` |
| Configuration | python-dotenv |
| Testing | pytest |

## Repository structure

```text
equitylens-ai/
├── analysis/
│   ├── balance_sheet_analyzer.py
│   ├── cash_flow_analyzer.py
│   ├── financial_data_pipeline.py
│   ├── financial_data_validator.py
│   ├── financial_health_analyzer.py
│   ├── financial_score_interpreter.py
│   ├── financial_scoring_engine.py
│   ├── growth_analyzer.py
│   ├── profitability_analyzer.py
│   └── unit_converter.py
├── evaluation/
│   └── evaluate_retrieval.py
├── generation/
│   ├── answer_generator.py
│   ├── business_intelligence_extractor.py
│   ├── citation_manager.py
│   ├── context_builder.py
│   ├── llm_client.py
│   └── prompt_builder.py
├── ingestion/
│   ├── document_classifier.py
│   ├── document_validator.py
│   ├── image_loader.py
│   ├── metadata_extractor.py
│   ├── pdf_loader.py
│   └── text_chunker.py
├── intelligence/
│   ├── business_intelligence.py
│   ├── business_intelligence_parser.py
│   ├── business_research_service.py
│   ├── company_profile.py
│   └── evidence_validator.py
├── market_data/
│   ├── financial_data_normalizer.py
│   ├── financial_data_service.py
│   └── market_data_client.py
├── retrieval/
│   ├── bm25_retriever.py
│   ├── hybrid_retriever.py
│   ├── query_rewriter.py
│   ├── reranker.py
│   └── retriever.py
├── storage/
│   ├── embedding_model.py
│   └── vector_store.py
├── tests/
├── .gitignore
├── main.py
└── requirements.txt
```

## Getting started

### Prerequisites

- Python 3.10 or later recommended.
- Git and pip.
- Tesseract OCR installed and available on your system `PATH` for document OCR.
- A Groq API key for LLM-based document answers and business intelligence extraction.
- Internet access for Yahoo Finance data retrieval, Groq requests, and first-time model downloads.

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

### 4. Install Tesseract OCR

The `pytesseract` package is a Python wrapper; the Tesseract OCR engine must be installed separately.

- **macOS:** `brew install tesseract`
- **Ubuntu / Debian:** `sudo apt install tesseract-ocr`
- **Windows:** Install Tesseract OCR and add its installation directory to `PATH`.

Check the installation:

```bash
tesseract --version
```

### 5. Configure the Groq API key

The current LLM client loads `key.env` from the repository root. Create the file with:

```env
GROQ_API_KEY=your_groq_api_key
```

Keep this key private. The repository's `.gitignore` excludes `key.env`; never commit API credentials.

### 6. Add documents for document research

Create the local input directory if it does not exist and place supported reports in `data/raw/`:

```bash
mkdir -p data/raw
```

The input documents and generated ChromaDB data are intended to remain local and are excluded from Git.

### 7. Run EquityLens AI

```bash
python main.py
```

Select:
- `1` for document research. Provide a PDF/image path and then ask a question about the report.
- `2` for company financial research. Provide a ticker such as `INFY.NS` and choose `annual` or `quarterly`.

## Example research questions

For an uploaded report:

- What was the company's revenue for the reported financial year?
- What was operating profit for the quarter ended September 2025?
- What were cash and cash equivalents at the reporting date?
- What risks does the company disclose in its annual report?
- What are the company's major business segments and revenue sources?

For company financial research, try a supported Yahoo Finance ticker such as `INFY.NS`, then review the returned statements, growth analysis, ratios, and data-coverage information.

## Evaluation and tests

The repository includes a retrieval evaluation script at `evaluation/evaluate_retrieval.py`. It compares BM25, dense vector retrieval, hybrid RRF retrieval, and hybrid retrieval with reranking using page-level Recall@5 and Mean Reciprocal Rank (MRR) on a small manually curated dataset. The evaluation script requires the expected documents and metadata to exist in the local ChromaDB collection.

The repository currently contains **33 test modules** under `tests/`. Run them with:

```bash
pytest -q
```

A test file count does not imply that the full suite has been run or passed in the current environment. Some components may download embedding / reranking models or require external services and local configuration. Live market-data and Groq behavior should be tested separately with appropriate network access and credentials.

## Data handling

- `key.env` contains the local Groq API key and is excluded from Git.
- `data/raw/` contains local source reports and is excluded from Git.
- `data/chroma_db/` contains the persistent local vector database and is excluded from Git.
- Python virtual environments, bytecode, and local system files are excluded from version control.

Do not commit API keys, private financial reports, generated vector databases, or other sensitive local artifacts.

## Current limitations

- **Market-data dependency:** Financial statements, company metadata, and historical prices depend on Yahoo Finance / yfinance availability, ticker coverage, and provider conventions. Values should be checked against official company filings.
- **Metric coverage:** Provider statement labels and available periods vary. The normalizer currently recognizes a configured set of metric names; unrecognized rows are not included in normalized analysis.
- **Financial scoring:** The score uses fixed rule thresholds and category weights. It is a heuristic summary of available fundamentals, not a validated investment model. Missing data changes which categories contribute to the score; the coverage percentage should always be considered.
- **Ratio assumptions:** Some ratios use simplified calculations and available period values. For example, average balance-sheet values may be preferable for return ratios when prior-period data is available.
- **Document validation and classification:** Financial-content checks, document classification, and company/year extraction are pattern-based heuristics and may misclassify unfamiliar documents.
- **OCR coverage:** Scanned PDF pages without selectable text use OCR. Mixed pages containing selectable text and image-only regions are not guaranteed to have every image region OCR-processed.
- **Retrieval coverage:** Query expansion uses a predefined synonym list and may not cover all accounting terms or company-specific language.
- **Citation verification:** Standard answer source matching uses heuristic term / figure matching; it is not full claim-level entailment verification. The business-intelligence workflow has a separate evidence-validation step, but extracted results still need review against the original report.
- **LLM output:** Prompt constraints reduce unsupported responses but cannot guarantee correctness. Verify material claims and figures against the original documents.
- **Product scope:** The current interface is a local CLI. A deployed web application, public API, automated portfolio recommendations, and a production-grade market-data pipeline are not part of the current implementation.

## Potential next steps

- Add stronger claim-level citation verification and clearer evidence spans for every generated answer.
- Expand retrieval evaluation across multiple companies, document types, and reporting periods; publish reproducible benchmark results.
- Add end-to-end tests for both CLI workflows using representative reports and market-data fixtures.
- Improve financial metric mapping and handle provider-specific statement variations.
- Review scoring thresholds and ratio methodology against documented financial-analysis conventions.
- Add comparison views for companies and reporting periods, followed by a user interface or API once the core workflows are robust.

## Author

**Sai Sailesh**  
[GitHub](https://github.com/sailesh1717v)

---

*EquityLens AI is an independent software project for financial research and document analysis. It is not investment advice. Verify market data and conclusions against original company disclosures before making financial decisions.*
