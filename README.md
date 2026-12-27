# EquityLens AI

**AI-assisted financial research and market intelligence for Indian equities.**

EquityLens AI is a Python project that brings together market screening, company financial analysis, report-based research, peer comparison, and a finance-focused LLM copilot. It is designed to make stock research more organized and evidence-aware—not to automate investment decisions.

> **Project status:** Actively developed. Includes a Streamlit market-intelligence dashboard and command-line research workflows. Market data is provider-dependent; scoring and summaries are analytical heuristics, not predictive or personalized investment advice.

## Key Features

### Market Intelligence Dashboard
- Streamlit dashboard for NSE stock screening and research.
- Technical indicators including EMA-20, EMA-50, RSI-14, volume ratio, and daily price change.
- Rank stocks using a rule-based technical score and signal classification.
- Screen for momentum, breakout, and volume-breakout candidates.
- Apply custom filters for price, RSI, volume, score, signal type, and EMA conditions.
- Scan a configurable number of stocks from the included NSE market universe.
- Yahoo Finance market data with caching where implemented.

### Financial Strength Analysis
- Fetch company profiles and annual or quarterly financial statements using `yfinance`.
- Normalize and validate reported financial metrics before analysis.
- Analyze revenue and earnings growth, profitability, returns, leverage, liquidity, and cash flow.
- Generate a weighted financial score with category scores, strengths, weaknesses, and data-coverage information.
- Screen stocks by financial strength and compare selected companies using available metrics.

### Company Research and Comparison
- Build company profiles from market data and analysis results.
- Generate structured business research from indexed financial reports, including business overview, products, segments, competitive advantages, risks, and revenue sources.
- Validate extracted report evidence and retain document/page references.
- Compare companies using available financial and business information.
- Produce competitor and peer-comparison reports; the peer selection and score methodology have limitations and should be reviewed against source data.

### Financial Document Research (RAG)
- Accept PDF and supported image reports; validate file types and financial content.
- Extract PDF text and use Tesseract OCR for scanned pages and images.
- Detect company and financial-year metadata, with manual fallback.
- Chunk documents and store embeddings plus metadata in ChromaDB.
- Retrieve evidence using dense vector search and BM25 keyword search.
- Expand selected financial query terms, combine rankings with Reciprocal Rank Fusion, and rerank candidates with a Cross-Encoder.
- Generate question answers through the Groq API with source document and page references.

### Earnings Intelligence (Phase 16)
- Maintain a local company watchlist with add/remove controls in the dashboard.
- Collect quarterly financial statement snapshots for watchlist companies through the Yahoo Finance data pipeline.
- Store successive collections locally and compare the newest available snapshot with the previous stored one.
- Calculate absolute and percentage changes across supported income statement, balance sheet, and cash-flow metrics.
- Flag selected significant declines or debt increases using configurable rule thresholds.
- Generate a concise Groq-powered earnings summary from the supplied comparison and detected alerts, with instructions to avoid unsupported figures and investment recommendations.
- Show insufficient-data or collection-failure states when history or provider data is missing.

**Monitoring scope:** The current implementation is user-triggered collection and comparison. It does not run a background scheduler or automatically notify users when a company reports results.

### Finance Copilot
- Finance-focused conversational assistant integrated into the dashboard.
- Answers general financial concept questions and interprets loaded screener, company research, valuation, and peer-comparison data.
- Uses dashboard context as primary evidence for company-specific responses and is prompted to avoid inventing missing figures.
- Does not provide personalized investment advice or guarantee market outcomes.

## Application Workflows

| Workflow | Entry point | What it provides |
|---|---|---|
| Market Intelligence Dashboard | Streamlit app | NSE technical screening, financial strength, company research, valuation information, peer comparison, and Finance Copilot |
| Document Research | CLI | Report ingestion, hybrid retrieval, reranking, LLM answer, and document/page sources |
| Company Financial Research | CLI | Company profile, historical prices, statements, financial analysis, scoring, and report-based business intelligence |
| Company Comparison | CLI | Financial and competitive comparison for a target company and supplied competitor tickers |\n| Earnings Intelligence | Dashboard | Watchlist-based quarterly data collection, stored-history comparison, rule-based alerts, and AI-generated summaries |

## Architecture

```text
EquityLens AI
├── Streamlit Market Intelligence Dashboard
│   ├── NSE Market Universe + Yahoo Finance Data
│   ├── Technical Indicators, Ranking + Custom Screening
│   ├── Financial Strength + Company Research
│   ├── Valuation + Peer Comparison
│   ├── Finance Copilot (dashboard context + Groq LLM)\n│   └── Earnings Intelligence (watchlist + snapshots + alerts + summary)
│
├── CLI Research Workflows
│   ├── Document Ingestion + OCR + Metadata
│   ├── Chunking + Sentence Transformer Embeddings
│   ├── ChromaDB + BM25 Hybrid Retrieval
│   ├── RRF + Cross-Encoder Reranking
│   ├── Groq Answer Generation + Source References
│   └── Yahoo Finance Statements + Financial Analysis
│
├── analysis/          Financial metrics, ratios, growth, scoring
├── ingestion/         PDF/image validation, OCR, metadata, chunking
├── retrieval/         Vector, BM25, hybrid retrieval, query expansion, reranking
├── generation/        Context, prompts, LLM answers, citations, business insights
├── intelligence/      Company profiles, comparison, evidence, copilot, earnings analysis, watchlist
├── market_data/       Yahoo Finance data access and normalization
├── market_intelligence/ Dashboard, indicators, screeners, ranking, caching
├── evaluation/        Retrieval evaluation utilities
└── tests/             Unit and offline test modules
```

## Technology Stack

| Area | Technologies |
|---|---|
| Language | Python |
| Dashboard | Streamlit |
| Data processing | pandas |
| Market data | yfinance / Yahoo Finance |
| Financial analysis | Custom Python modules |
| Document processing | PyMuPDF, Pillow |
| OCR | pytesseract + Tesseract OCR engine |
| Tokenization | tiktoken |
| Embeddings | Sentence Transformers, `all-MiniLM-L6-v2` |
| Vector database | ChromaDB |
| Keyword search | rank-bm25 |
| Hybrid retrieval | Reciprocal Rank Fusion |
| Reranking | Sentence Transformers Cross-Encoder |
| LLM | Groq API (default document-answer model: `openai/gpt-oss-120b`) |
| Configuration | python-dotenv |
| Testing | pytest / unittest |

## Getting Started

### Prerequisites
- Python 3.10+
- Git and pip
- Internet access for market-data requests, LLM calls, and initial model downloads
- Groq API key for LLM-backed workflows
- Tesseract OCR installed and available on your system `PATH` for OCR
- Streamlit installed to run the dashboard

### 1. Clone and set up the environment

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

### 2. Install Python dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
pip install streamlit
```

### 3. Install Tesseract OCR

- **macOS:** `brew install tesseract`
- **Ubuntu / Debian:** `sudo apt install tesseract-ocr`
- **Windows:** Install Tesseract OCR and add its installation directory to `PATH`.

Verify:
```bash
tesseract --version
```

### 4. Configure Groq

Create `key.env` in the repository root:

```env
GROQ_API_KEY=your_groq_api_key
```

Keep credentials private. The repository's `.gitignore` is intended to exclude local secrets.

### 5. Run the dashboard

```bash
streamlit run market_intelligence/dashboard.py
```

### 6. Run the command-line workflows

```bash
python main.py
```

Choose Document Research, Company Financial Research, or Company Comparison from the CLI menu.

For document research, place reports in the local `data/raw/` directory or provide the supported file path when prompted. The generated ChromaDB collection and local report files are intended to stay out of version control.

## Testing and Evaluation

Run the automated test suite:

```bash
pytest -q
```

The repository includes unit and offline tests for ingestion, retrieval, analysis, scoring, market data handling, company intelligence, and comparison workflows. Retrieval evaluation utilities are available under `evaluation/`.

**Tests are not claimed as passing here:** run the suite in your own configured environment and review any external-service or model-download requirements. Live Yahoo Finance and Groq integrations should be checked separately.

## Limitations and Responsible Use

- Yahoo Finance / `yfinance` data may be incomplete, delayed, unavailable, or mapped differently from official filings.
- NSE ticker coverage and statement history vary by company.
- Technical and financial scores use fixed rules or weights; they are heuristic screening aids, not validated forecasts.
- Company valuation metrics depend on provider coverage and definitions; they do not constitute a full intrinsic valuation model.
- Report validation, metadata detection, query expansion, and some citation matching use heuristics.
- LLM-generated answers can still contain errors. Verify important claims and figures against original company disclosures and retrieved source pages.
- Competitor identification and comparisons may be limited by selected tickers, data coverage, and available report evidence.
- The dashboard and CLI are research tools; they do not guarantee returns, issue trade signals as financial advice, or account for an individual's risk profile.

## Future Work

Potential areas for continued development include scheduled earnings collection and notifications, stronger claim-level evidence checks, broader and reproducible retrieval benchmarks, more robust financial metric coverage, end-to-end integration tests, improved valuation methodology, and deployment hardening.

## Author

**Sai Sailesh**  
[GitHub Profile](https://github.com/sailesh1717v) · [LinkedIn](https://www.linkedin.com/in/gsaisailesh/)

---

*EquityLens AI is an independent software project for financial research and document analysis. It is not investment advice. Verify data and conclusions against original company disclosures before making financial decisions.*
