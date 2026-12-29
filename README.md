# EquityLens AI

**An AI-assisted financial research and market intelligence platform for Indian equities.**

EquityLens AI combines a Streamlit market dashboard, financial statement analysis, company research, document-grounded Q&A, peer comparison, and quarterly-results tracking in one Python project. It is designed to help users explore market data and company disclosures through explainable screening rules and evidence-oriented research workflows.

> **Project status:** Completed personal project with an actively developed codebase. Data availability and LLM output quality depend on external providers; this is a research and analysis tool, not an investment-advice or automated trading system.

## Live Demo

[Launch EquityLens AI](https://sailesh1717v-equitylens-ai-market-intelligencedashboard-tfwsvc.streamlit.app/)

## Highlights

- **Market intelligence dashboard:** Scan an NSE equity universe, inspect market moves, and filter candidates using technical indicators and custom screening criteria.
- **Technical screening:** EMA 20/EMA 50, RSI, volume ratio, price change, rule-based ranking, and momentum/breakout filters.
- **Financial strength screening:** Analyze available company statements using growth, profitability, balance-sheet, cash-flow, and financial-health metrics.
- **Company research:** Combine company profile information, historical prices, financial statements, calculated metrics, and report-based business insights.
- **Document research with RAG:** Ingest financial PDFs and images, extract text with OCR where needed, retrieve relevant passages using vector and BM25 search, fuse and rerank results, and generate answers with source references.
- **Company and competitor comparison:** Compare financial metrics and business intelligence for a target company and supplied peer tickers.
- **Finance Copilot:** Ask finance and company questions using dashboard research context, supported by a Groq-hosted language model.
- **Earnings intelligence:** Maintain a local watchlist, collect quarterly statement snapshots, compare saved periods, flag selected financial changes, and generate evidence-based summaries.
- **Evaluation utilities:** Check business evidence against retrieved passages, estimate answer groundedness using text matching, and run a small six-question keyword benchmark. These are lightweight diagnostic checks—not a validated semantic evaluation benchmark.

## Application Workflows

| Workflow | Interface | What it provides |
|---|---|---|
| Market Intelligence | Streamlit dashboard | NSE market scanning, technical indicators, ranking, and custom screening |
| Financial Strength | Streamlit dashboard | Rule-based screening from available financial statement data |
| Company Research | Dashboard / CLI | Profile, statements, metrics, financial analysis, and business insights |
| Document Research | CLI / dashboard document workflow | Financial report ingestion, hybrid retrieval, reranking, LLM Q&A, and source references |
| Company Comparison | CLI | Financial and business comparison for selected competitor tickers |
| Finance Copilot | Streamlit dashboard | Finance Q&A using dashboard context and an LLM |
| Earnings Intelligence | Streamlit dashboard | Watchlist, user-triggered quarterly collection, saved-history comparisons, alerts, and AI summaries |

## Architecture

```text
EquityLens AI
├── Streamlit Market Intelligence Dashboard
│   ├── NSE Market Universe + Yahoo Finance Data
│   ├── Indicators, Ranking + Custom Screening
│   ├── Financial Strength + Company Research
│   ├── Valuation + Peer Comparison
│   ├── Finance Copilot
│   └── Earnings Intelligence + Watchlist
│
├── CLI Research Workflows
│   ├── PDF / Image Ingestion + OCR + Metadata
│   ├── Chunking + Sentence Transformer Embeddings
│   ├── ChromaDB + BM25 Hybrid Retrieval
│   ├── Reciprocal Rank Fusion + Cross-Encoder Reranking
│   ├── Groq Answer Generation + Source References
│   └── Financial Data + Company Comparison
│
├── analysis/              Financial metrics, ratios, growth, scoring
├── ingestion/             File validation, OCR, metadata, chunking
├── retrieval/             Vector/BM25 search, query expansion, reranking
├── generation/             Prompts, context, LLM answers, citations, insights
├── intelligence/           Company research, comparisons, copilot, earnings
├── market_data/             Yahoo Finance access and data normalization
├── market_intelligence/     Dashboard, indicators, screeners, ranking, caching
├── evaluation/              Evidence, groundedness, benchmark, retrieval evaluation
├── storage/                 Embeddings and ChromaDB vector store
└── tests/                   Unit and offline test modules
```

## Technology Stack

| Area | Tools |
|---|---|
| Language | Python |
| Dashboard | Streamlit |
| Data processing | pandas |
| Market data | yfinance / Yahoo Finance |
| Document processing | PyMuPDF, Pillow, pytesseract |
| OCR engine | Tesseract OCR |
| Tokenization | tiktoken |
| Embeddings | Sentence Transformers — `all-MiniLM-L6-v2` |
| Vector storage | ChromaDB |
| Keyword retrieval | rank-bm25 |
| Retrieval pipeline | Hybrid search, Reciprocal Rank Fusion, Cross-Encoder reranking |
| LLM | Groq API (default document-answer model: `openai/gpt-oss-120b`) |
| Configuration | python-dotenv |
| Testing | pytest / unittest |

## Getting Started

### Prerequisites

- Python 3.10+
- Git and pip
- Internet access for market data, Groq requests, and initial embedding/reranker model downloads
- Groq API key for LLM-backed workflows
- Tesseract OCR installed and available on your system `PATH`
- Streamlit installed to run the dashboard

### 1. Clone the repository

```bash
git clone https://github.com/sailesh1717v/equitylens-ai.git
cd equitylens-ai
python -m venv .venv
```

**macOS / Linux**
```bash
source .venv/bin/activate
```

**Windows PowerShell**
```powershell
.venv\Scripts\Activate.ps1
```

### 2. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
pip install streamlit
```

### 3. Install Tesseract OCR

- **macOS:** `brew install tesseract`
- **Ubuntu / Debian:** `sudo apt install tesseract-ocr`
- **Windows:** Install Tesseract OCR and add its installation directory to `PATH`.

Confirm installation:
```bash
tesseract --version
```

### 4. Configure the Groq API key

Create a local `key.env` file in the repository root:

```env
GROQ_API_KEY=your_groq_api_key
```

Do not commit API keys or other credentials. The repository's `.gitignore` is intended to keep local secrets and generated artifacts out of version control.

### 5. Launch the dashboard

```bash
streamlit run market_intelligence/dashboard.py
```

### 6. Run CLI workflows

```bash
python main.py
```

Use the CLI menu to select document research, company financial research, or company comparison. For report research, provide a supported financial report PDF or image when prompted. Local source documents and generated vector-store data should remain on your machine.

## Tests

Run the automated tests with:

```bash
pytest -q
```

The test suite covers document ingestion and validation, chunking, retrieval, answer generation, financial metrics and scoring, market data processing, company intelligence, comparisons, earnings workflows, and evaluation utilities.

**No test-pass count is stated in this README.** Run the suite in your own environment and review any tests that require external APIs, network access, or model downloads. Live Yahoo Finance and Groq integrations should also be checked separately.

## Design Notes and Limitations

- Market and financial data are sourced primarily from Yahoo Finance through `yfinance`; fields may be missing, delayed, inconsistent, or differ from official filings.
- NSE coverage and financial statement history depend on provider availability and ticker mapping.
- Technical and financial scores are rule-based heuristics, not predictive models or validated investment signals.
- Valuation outputs are data-driven indicators and do not represent a complete intrinsic valuation.
- Document validation, company/year extraction, query expansion, and citation matching use heuristic methods.
- Groundedness and benchmark evaluation use text matching and keyword checks; their scores should not be interpreted as reliable measures of factual correctness or model performance.
- LLM responses may contain errors even when source references are provided. Verify material claims against original company disclosures.
- Earnings collection and comparison are user-triggered; the project does not currently provide scheduled background monitoring or push notifications.
- EquityLens AI does not execute trades, guarantee returns, or provide personalized financial advice.

## Future Improvements

Potential next steps include stronger semantic claim verification, reproducible evaluation with labeled datasets, integration and CI testing, scheduled earnings collection and notifications, broader provider coverage, deployment configuration, and more robust valuation methodology.

## Author

**Sai Sailesh**  
[GitHub](https://github.com/sailesh1717v) · [LinkedIn](https://www.linkedin.com/in/gsaisailesh/)

---

*EquityLens AI is an independent financial research and document-analysis project. It is not investment advice. Validate data and conclusions against original company disclosures before making financial decisions.*
