import streamlit as st
import pandas as pd
import yfinance as yf
try:
    import plotly.graph_objects as go
except ImportError:
    go = None
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import tempfile
import re
from html import escape
from ingestion.pdf_loader import load_pdf
from ingestion.image_loader import load_image
from ingestion.document_validator import detect_file_type, validate_financial_content
from ingestion.text_chunker import chunk_pages
from ingestion.metadata_extractor import detect_company, detect_financial_year
from ingestion.document_classifier import classify_document
from storage.embedding_model import generate_embedding
from storage.vector_store import store_chunks
from retrieval.hybrid_retriever import hybrid_search
from retrieval.reranker import rerank_documents
from generation.answer_generator import generate_answer
from market_intelligence.market_scanner import scan_market
from market_intelligence.custom_screener import apply_custom_filters
from market_intelligence.market_universe import load_market_universe
from market_intelligence.financial_strength_screener import screen_financial_strength
from market_data.financial_data_service import fetch_company_financial_data
from analysis.financial_data_pipeline import process_financial_data
from analysis.company_research_insights import generate_company_insights
from analysis.peer_comparison import compare_companies
from intelligence.financial_copilot import answer_financial_question
from intelligence.financial_copilot_context import build_copilot_context
from intelligence.watchlist_manager import load_watchlist, add_company, remove_company

@st.cache_data(ttl=3600)
def fetch_valuation_data(symbol):
    ticker_symbol = str(symbol).strip().upper()
    if not ticker_symbol.endswith(".NS"):
        ticker_symbol += ".NS"

    try:
        info = yf.Ticker(ticker_symbol).info or {}
    except Exception as error:
        return {"error": str(error)}

    fields = {
        "current_price": info.get("currentPrice", info.get("regularMarketPrice")),
        "trailing_pe": info.get("trailingPE"),
        "forward_pe": info.get("forwardPE"),
        "price_to_book": info.get("priceToBook"),
        "earnings_yield_pct": None,
        "market_cap": info.get("marketCap"),
        "sector": info.get("sector", "Unavailable"),
        "industry": info.get("industry", "Unavailable"),
        "fifty_two_week_low": info.get("fiftyTwoWeekLow"),
        "fifty_two_week_high": info.get("fiftyTwoWeekHigh"),
        "currency": info.get("currency", "INR"),
    }

    pe = fields["trailing_pe"]
    if isinstance(pe, (int, float)) and pe > 0:
        fields["earnings_yield_pct"] = 100 / pe

    return fields

st.set_page_config(
    page_title="EquityLens AI | Market Intelligence",
    page_icon="📈",
    layout="wide",
)


st.markdown("""
<style>
:root { --el-ink:#e8edf5; --el-muted:#9ba9bd; --el-panel:#111c2b; --el-panel-2:#172538; --el-line:#26384d; --el-accent:#35c6a1; --el-blue:#78a9ff; }
.stApp { background: radial-gradient(ellipse at 12% 0%, #17263a 0%, #0b1220 43%, #080e18 100%); color:var(--el-ink); }
[data-testid="stHeader"] { background:rgba(8,14,24,.78); }
[data-testid="stAppViewContainer"] > .main { background:transparent; }
.block-container { max-width:1740px; padding:1.15rem 1.45rem 2.2rem; }
[data-testid="stSidebar"] { background:linear-gradient(180deg,#101b2a 0%,#0b1421 100%); border-right:1px solid var(--el-line); }
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h1, [data-testid="stSidebar"] h2, [data-testid="stSidebar"] h3 { color:#f0f5fb; letter-spacing:-.02em; }
[data-testid="stMarkdownContainer"] h1 { font-size:2.45rem; font-weight:750; letter-spacing:-.045em; color:#f4f7fc; }
[data-testid="stMarkdownContainer"] h2 { color:#edf3fb; font-weight:700; letter-spacing:-.025em; }
[data-testid="stMarkdownContainer"] h3 { color:#dce8f5; font-weight:650; }
[data-testid="stCaptionContainer"] { color:var(--el-muted); }
[data-testid="stMetric"] { background:linear-gradient(145deg,rgba(24,39,58,.94),rgba(15,25,39,.96)); border:1px solid #2a4058; border-radius:14px; padding:17px 19px; box-shadow:0 10px 28px rgba(0,0,0,.14); }
[data-testid="stMetricLabel"] { color:#a9b8ca; font-size:.88rem; }
[data-testid="stMetricValue"] { color:#f2f7fd; font-weight:750; }
[data-testid="stMetricDelta"] { font-weight:600; }
[data-testid="stVerticalBlockBorderWrapper"] { border-color:#293c52 !important; border-radius:15px !important; background:rgba(16,28,43,.52); }
[data-testid="stExpander"] { border:1px solid #2a3d52; border-radius:12px; background:rgba(16,27,42,.72); }
[data-testid="stDataFrame"], [data-testid="stTable"] { border:1px solid #293c52; border-radius:12px; overflow:hidden; }
.stButton > button, .stFormSubmitButton > button { border-radius:9px; border:1px solid #31516a; font-weight:650; transition:all .18s ease; }
.stButton > button[kind="primary"], .stFormSubmitButton > button[kind="primary"], [data-testid="stButton"] button[kind="primary"], [data-testid="stFormSubmitButton"] button[kind="primary"] { background:linear-gradient(110deg,#087d69,#20b58d) !important; border-color:#32c9a2 !important; color:#f4fffb !important; box-shadow:0 7px 18px rgba(25,178,137,.16); }
.st-key-copilot_chat_form [data-testid="stFormSubmitButton"] button, .st-key-copilot_chat_form button { background:linear-gradient(110deg,#087d69,#20b58d) !important; border:1px solid #32c9a2 !important; color:#f4fffb !important; box-shadow:0 7px 18px rgba(25,178,137,.20) !important; }
.st-key-copilot_chat_form [data-testid="stFormSubmitButton"] button:hover, .st-key-copilot_chat_form button:hover { background:linear-gradient(110deg,#09977d,#29c99d) !important; border-color:#55e4bd !important; transform:translateY(-1px); }
/* Streamlit form-submit buttons use primaryFormSubmit, not primary. */
.stApp button[kind="primaryFormSubmit"],
.stApp button[data-testid="stBaseButton-primaryFormSubmit"],
.stApp [data-testid="stFormSubmitButton"],
.stApp [data-testid="stFormSubmitButton"] button,
.stApp .st-key-copilot_chat_form button,
.stApp .st-key-copilot_chat_form [data-testid="stFormSubmitButton"] {
    background:#119c7e !important;
    background-color:#119c7e !important;
    background-image:linear-gradient(110deg,#087d69,#20b58d) !important;
    border:1px solid #55e4bd !important;
    color:#f7fffc !important;
    -webkit-text-fill-color:#f7fffc !important;
    opacity:1 !important;
    box-shadow:0 7px 18px rgba(25,178,137,.26) !important;
}
.stApp button[kind="primaryFormSubmit"]:hover,
.stApp button[data-testid="stBaseButton-primaryFormSubmit"]:hover,
.stApp [data-testid="stFormSubmitButton"]:hover,
.stApp .st-key-copilot_chat_form button:hover {
    background:#18b892 !important;
    background-image:linear-gradient(110deg,#09977d,#29c99d) !important;
    border-color:#75f1cd !important;
    color:#ffffff !important;
    -webkit-text-fill-color:#ffffff !important;
}
.stButton > button:hover { border-color:#49d4b0; transform:translateY(-1px); box-shadow:0 6px 18px rgba(35,180,145,.16); }
[data-testid="stTextInput"] input, [data-testid="stNumberInput"] input, [data-testid="stSelectbox"] div[data-baseweb="select"], [data-testid="stTextArea"] textarea { background:#111d2c; border-color:#2c4056; border-radius:9px; }
[data-testid="stRadio"] label, [data-testid="stCheckbox"] label { color:#d8e2ee; }
hr { border-color:#26384d; }
[data-testid="stAlert"] { border-radius:12px; border:1px solid #2b4057; }
[data-testid="stPlotlyChart"] { border:1px solid #26384d; border-radius:14px; background:rgba(14,23,36,.55); padding:8px; }
[data-testid="stChatMessage"] { border:1px solid #26384d; border-radius:12px; background:rgba(18,30,46,.75); }
footer { visibility:hidden; }

.el-top-brand { display:flex; align-items:center; gap:13px; padding:2px 0 15px; border-bottom:1px solid #26384d; margin-bottom:14px; opacity:1 !important; filter:none !important; }
.el-brand-mark,.el-sidebar-logo { width:39px; height:39px; border-radius:12px; display:flex; align-items:center; justify-content:center; color:#061b18; font-size:15px; font-weight:900; letter-spacing:-.06em; background:linear-gradient(145deg,#4be0b2,#159b7d); box-shadow:0 6px 20px rgba(37,196,155,.2); }
.el-top-brand .el-brand-mark { background:linear-gradient(145deg,#62f0c4,#19b990) !important; color:#05241d !important; box-shadow:0 0 0 1px rgba(111,255,215,.28),0 8px 26px rgba(37,196,155,.34) !important; opacity:1 !important; filter:brightness(1.12) saturate(1.15) !important; }
.el-brand-name { color:#ffffff !important; font-size:1.25rem; font-weight:850; letter-spacing:-.045em; line-height:1.1; opacity:1 !important; text-shadow:0 2px 18px rgba(0,0,0,.28); }
.el-top-brand .el-brand-name span { color:#48e0b4 !important; }
.stApp .el-top-brand,
.stApp .el-top-brand > div,
.stApp .el-top-brand .el-brand-name,
.stApp .el-top-brand .el-brand-name span,
.stApp .el-top-brand .el-brand-subtitle,
.stApp .el-top-brand .el-topbar-status {
    opacity:1 !important;
    filter:none !important;
    -webkit-text-fill-color:currentColor !important;
}
.stApp .el-top-brand .el-brand-name { color:#f8fbff !important; text-shadow:0 2px 20px rgba(0,0,0,.5),0 0 18px rgba(90,220,190,.12) !important; }
.stApp .el-top-brand .el-brand-name span { color:#51e4b8 !important; }
.stApp .el-top-brand .el-brand-subtitle { color:#c1cedd !important; }
.stApp .el-top-brand .el-brand-mark { opacity:1 !important; filter:brightness(1.22) saturate(1.25) !important; }
.el-brand-name span,.el-sidebar-title span { color:#35c6a1; }
.el-brand-subtitle,.el-sidebar-subtitle { color:#a6b8cb; font-size:.62rem; font-weight:800; letter-spacing:.16em; margin-top:4px; opacity:1 !important; }
.el-topbar-status { margin-left:auto; color:#95a7bb; font-size:.68rem; font-weight:750; letter-spacing:.12em; display:flex; align-items:center; gap:8px; }
.el-status-dot { width:7px; height:7px; border-radius:50%; background:#35c6a1; box-shadow:0 0 12px rgba(53,198,161,.75); }
.el-source-status { border:1px solid #26384d; border-radius:11px; background:linear-gradient(145deg,rgba(21,35,53,.9),rgba(12,22,35,.9)); padding:10px 13px; min-height:58px; }
.el-source-label { font-size:.58rem; color:#7f91a7; font-weight:800; letter-spacing:.16em; }
.el-source-value { color:#dce6f2; font-size:.82rem; font-weight:700; margin-top:4px; }
.el-source-value span { color:#35c6a1; }
.el-source-note { color:#75879c; font-size:.65rem; margin-top:2px; }
.el-market-strip { display:flex; align-items:center; flex-wrap:wrap; gap:13px; padding:10px 14px; margin:4px 0 21px; border:1px solid #26384d; border-radius:10px; background:rgba(14,24,38,.72); color:#8fa1b6; font-size:.62rem; font-weight:750; letter-spacing:.1em; }
.el-market-strip-label { color:#35c6a1; }
.el-market-strip-separator { width:1px; height:13px; background:#33465c; }
.el-sidebar-brand { display:flex; align-items:center; gap:11px; padding:11px 3px 20px; margin-bottom:18px; border-bottom:1px solid #26384d; }
.el-sidebar-logo { width:34px; height:34px; border-radius:10px; }
.el-sidebar-title { color:#eef4fb; font-size:1.08rem; font-weight:800; letter-spacing:-.04em; }
.el-sidebar-section { margin:17px 0 8px; color:#8194aa; font-size:.63rem; font-weight:850; letter-spacing:.16em; }
.el-sidebar-hint { color:#91a2b6; font-size:.72rem; line-height:1.55; padding:0 2px; }
.el-page-heading { padding:3px 0 15px; }
.el-eyebrow { color:#35c6a1; font-size:.65rem; font-weight:850; letter-spacing:.19em; margin-bottom:7px; }
.el-page-title { color:#f2f6fc; font-size:1.8rem; font-weight:800; letter-spacing:-.045em; line-height:1.18; }
.el-page-description { color:#91a3b8; font-size:.84rem; margin-top:7px; }
.el-rail-heading { display:flex; align-items:center; gap:10px; padding:12px 14px; margin-bottom:12px; border:1px solid #2b4057; border-radius:13px; background:linear-gradient(145deg,rgba(23,41,61,.96),rgba(13,24,38,.96)); }
.el-rail-icon { width:33px; height:33px; border-radius:10px; display:flex; align-items:center; justify-content:center; color:#09221d; font-size:1.15rem; background:linear-gradient(145deg,#51e0b1,#1ba886); }
.el-rail-title { color:#f1f6fc; font-size:1.02rem; font-weight:800; letter-spacing:-.025em; }
.el-rail-subtitle { color:#8fa1b6; font-size:.68rem; margin-top:2px; }
.el-rail-section-title { color:#8ca0b5; font-size:.64rem; font-weight:850; letter-spacing:.16em; margin:23px 0 10px; }
.el-indexed-pill { display:inline-block; color:#42d9a8; background:rgba(25,161,119,.14); border:1px solid rgba(53,198,161,.25); padding:3px 8px; border-radius:20px; font-size:.58rem; font-weight:850; letter-spacing:.1em; }
.el-pulse-row { display:flex; justify-content:space-between; align-items:center; padding:9px 3px; border-bottom:1px solid #22354a; color:#d5e0ec; font-size:.8rem; }
.el-pulse-row strong { font-size:.78rem; }
.el-rail-footnote { color:#73869d; font-size:.65rem; line-height:1.55; margin-top:20px; padding:12px 2px; border-top:1px solid #26384d; }
[data-testid="stHorizontalBlock"] { align-items:stretch; }
[data-testid="stMetric"] { min-height:108px; }
[data-testid="stSidebar"] [data-testid="stRadio"] > div { gap:.25rem; }
[data-testid="stSidebar"] [data-testid="stRadio"] label { padding:9px 10px; border-radius:10px; border:1px solid transparent; transition:background .18s ease,border-color .18s ease; }
[data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked) { background:linear-gradient(100deg,rgba(35,190,148,.17),rgba(35,190,148,.06)); border-color:rgba(53,198,161,.26); }
[data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked) p { color:#eafff7 !important; font-weight:750; }
[data-testid="stSidebar"] [data-testid="stRadio"] label:hover { background:rgba(53,198,161,.08); }
[data-testid="stSidebar"] [data-testid="stRadio"] label:hover { background:rgba(53,198,161,.08); }
[data-testid="stForm"] { border:0; padding:0; }
.el-top-brand + div [data-testid="stFormSubmitButton"] button { min-height:39px; }
@media (max-width:1100px) { .el-topbar-status { display:none; } .el-market-strip { gap:8px; font-size:.55rem; } }
@media (max-width:800px) { .el-page-title { font-size:1.45rem; } .el-source-status { margin-top:8px; } .el-market-strip-separator { display:none; } }


.el-kpi-grid { display:grid; grid-template-columns:repeat(4,minmax(0,1fr)); gap:11px; margin:2px 0 17px; }
.el-kpi-card { position:relative; min-width:0; min-height:112px; padding:14px 15px 13px; overflow:hidden; border:1px solid #2a4058; border-radius:14px; background:linear-gradient(145deg,rgba(24,40,60,.98),rgba(13,24,38,.98)); box-shadow:0 10px 24px rgba(0,0,0,.13); }
.el-kpi-card:after { content:""; position:absolute; right:-24px; top:-35px; width:92px; height:92px; border-radius:50%; background:radial-gradient(circle,rgba(53,198,161,.13),transparent 68%); pointer-events:none; }
.el-kpi-label { position:relative; z-index:1; color:#a9b8ca; font-size:.69rem; font-weight:750; letter-spacing:.055em; text-transform:uppercase; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
.el-kpi-value { position:relative; z-index:1; color:#f1f7fd; font-size:1.5rem; line-height:1.25; font-weight:800; letter-spacing:-.035em; margin-top:11px; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
.el-kpi-foot { position:relative; z-index:1; margin-top:7px; color:#8fa2b8; font-size:.66rem; font-weight:650; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
.el-kpi-foot.positive { color:#49d7a8; } .el-kpi-foot.negative { color:#ff8292; }
.el-empty-state { position:relative; overflow:hidden; border:1px solid #2a435a; border-radius:16px; padding:22px 23px 19px; margin:5px 0 16px; background:linear-gradient(135deg,rgba(23,42,62,.98),rgba(13,24,38,.98)); box-shadow:0 14px 30px rgba(0,0,0,.15); }
.el-empty-state:before { content:""; position:absolute; right:-70px; top:-105px; width:260px; height:260px; border-radius:50%; background:radial-gradient(circle,rgba(42,203,160,.15),transparent 68%); }
.el-empty-eyebrow { position:relative; color:#4dd5ad; font-size:.62rem; letter-spacing:.17em; font-weight:850; }
.el-empty-title { position:relative; color:#f2f7fd; font-size:1.2rem; font-weight:800; letter-spacing:-.025em; margin-top:8px; }
.el-empty-copy { position:relative; max-width:640px; color:#a7b7c9; font-size:.78rem; line-height:1.65; margin-top:6px; }
.el-empty-steps { position:relative; display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:9px; margin-top:17px; }
.el-empty-step { min-width:0; border:1px solid rgba(116,145,174,.2); border-radius:11px; padding:11px 12px; background:rgba(7,16,27,.28); }
.el-step-no { display:block; color:#35c6a1; font-size:.58rem; font-weight:850; letter-spacing:.15em; }
.el-step-title { display:block; color:#e5edf6; font-size:.72rem; font-weight:750; margin-top:5px; }
.el-step-copy { display:block; color:#8296ad; font-size:.62rem; line-height:1.45; margin-top:3px; }
.el-disclaimer { border-top:1px solid #26384d; padding:12px 1px 5px; margin:18px 0 18px; color:#72849a; font-size:.64rem; line-height:1.6; }
.el-rail-empty { border:1px solid #2a4057; border-radius:12px; padding:14px; background:linear-gradient(145deg,rgba(18,32,49,.72),rgba(11,20,33,.72)); }
.el-rail-empty-title { color:#eaf1f9; font-size:.78rem; font-weight:750; }
.el-rail-empty-copy { color:#8ea1b7; font-size:.68rem; line-height:1.55; margin-top:5px; }
@media (max-width:1050px) { .el-kpi-grid { grid-template-columns:repeat(2,minmax(0,1fr)); } }
@media (max-width:800px) { .el-empty-steps { grid-template-columns:1fr; } .el-kpi-card { min-height:100px; } }

@media (max-width:900px) { .block-container { padding:1.2rem 1rem 2rem; } [data-testid="stMarkdownContainer"] h1 { font-size:1.9rem; } }


.el-results-panel { margin:10px 0 18px; border:1px solid #2b4058; border-radius:15px; overflow:hidden; background:linear-gradient(145deg,rgba(17,30,47,.96),rgba(9,18,30,.96)); box-shadow:0 12px 30px rgba(0,0,0,.16); }
.el-results-panel-head { display:flex; justify-content:space-between; align-items:center; gap:12px; padding:14px 16px 12px; border-bottom:1px solid rgba(87,116,148,.2); background:linear-gradient(100deg,rgba(30,51,73,.55),rgba(13,25,40,.18)); }
.el-results-eyebrow { color:#39cba4; font-size:.58rem; font-weight:850; letter-spacing:.16em; }
.el-results-title { color:#edf4fc; font-size:.96rem; font-weight:780; letter-spacing:-.02em; margin-top:3px; }
.el-table-subtitle { color:#879bb2; font-size:.68rem; line-height:1.45; margin-top:3px; }
.el-results-count { flex-shrink:0; padding:5px 9px; border:1px solid rgba(53,198,161,.25); border-radius:20px; color:#58dcb7; background:rgba(24,158,119,.10); font-size:.58rem; font-weight:850; letter-spacing:.08em; }
.el-table-scroll { overflow:auto; scrollbar-color:#35516d #0b1725; scrollbar-width:thin; }
.el-data-table { width:100%; min-width:760px; border-collapse:separate; border-spacing:0; color:#dce6f1; font-size:.73rem; line-height:1.45; }
.el-data-table thead th { position:sticky; top:0; z-index:2; padding:11px 12px; background:#17283d; color:#9eb2c8; border-bottom:1px solid #344b65; text-align:left; white-space:nowrap; font-size:.61rem; font-weight:850; letter-spacing:.08em; text-transform:uppercase; }
.el-data-table tbody td { padding:10px 12px; border-bottom:1px solid rgba(73,99,127,.17); vertical-align:middle; background:rgba(10,20,32,.28); }
.el-data-table tbody tr:nth-child(even) td { background:rgba(25,41,60,.34); }
.el-data-table tbody tr:hover td { background:rgba(53,198,161,.075); }
.el-data-table tbody tr:last-child td { border-bottom:0; }
.el-data-table td.numeric { text-align:right; font-variant-numeric:tabular-nums; white-space:nowrap; }
.el-data-table td.descriptive { min-width:150px; max-width:260px; white-space:normal; }
.el-data-table td.positive-value { color:#55d9aa; font-weight:700; }
.el-data-table td.negative-value { color:#ff8795; font-weight:700; }
.el-cell-badge { display:inline-flex; align-items:center; padding:3px 8px; border-radius:20px; border:1px solid transparent; font-size:.63rem; font-weight:800; white-space:nowrap; }
.el-cell-badge.positive { color:#55ddb0; background:rgba(36,181,135,.13); border-color:rgba(53,198,161,.23); }
.el-cell-badge.negative { color:#ff98a2; background:rgba(224,76,96,.12); border-color:rgba(255,126,142,.22); }
.el-cell-badge.neutral,.el-cell-badge.muted { color:#a8bad0; background:rgba(117,145,176,.12); border-color:rgba(117,145,176,.2); }
.el-score-pill { display:inline-block; min-width:44px; text-align:center; padding:4px 8px; border-radius:8px; color:#dffff4; background:linear-gradient(135deg,rgba(29,166,126,.24),rgba(19,91,82,.18)); border:1px solid rgba(55,204,161,.28); font-weight:850; font-variant-numeric:tabular-nums; }
.el-chart-heading { color:#e4edf7; font-size:.86rem; font-weight:780; letter-spacing:-.01em; margin:12px 0 6px; }
[data-testid="stPlotlyChart"] { border:1px solid #293f58 !important; border-radius:14px !important; background:linear-gradient(145deg,rgba(15,27,42,.78),rgba(8,16,27,.72)) !important; padding:5px 7px !important; }
.el-detail-grid { display:grid; grid-template-columns:repeat(var(--detail-columns,3),minmax(0,1fr)); gap:9px; margin:8px 0 16px; }
.el-detail-card { min-width:0; padding:12px 13px; border:1px solid #293f57; border-radius:12px; background:linear-gradient(145deg,rgba(23,40,60,.88),rgba(12,23,37,.88)); }
.el-detail-label { color:#8fa4bb; font-size:.59rem; letter-spacing:.1em; text-transform:uppercase; font-weight:850; }
.el-detail-value { color:#e6eef8; font-size:.79rem; line-height:1.45; font-weight:700; margin-top:5px; overflow-wrap:anywhere; }
.el-evidence-text { max-height:300px; overflow:auto; padding:13px 14px; color:#c9d7e5; background:rgba(7,15,25,.55); border:1px solid rgba(76,105,136,.24); border-radius:10px; font-size:.76rem; line-height:1.65; white-space:pre-wrap; overflow-wrap:anywhere; }
.el-insight-card { padding:13px 14px; border:1px solid #2a4058; border-radius:12px; background:linear-gradient(145deg,rgba(21,37,55,.85),rgba(11,21,34,.85)); margin:7px 0; color:#c9d7e5; font-size:.78rem; line-height:1.55; }
.el-insight-card strong { color:#edf5fd; }
@media (max-width:1000px) { .el-detail-grid { grid-template-columns:repeat(2,minmax(0,1fr)); } }
@media (max-width:650px) { .el-results-panel-head { align-items:flex-start; } .el-detail-grid { grid-template-columns:1fr; } .el-data-table { min-width:680px; } }



/* Unified premium controls: selectors, inputs, ranges and upload zones */
[data-testid="stWidgetLabel"] p,
[data-testid="stWidgetLabel"] label,
[data-testid="stMarkdownContainer"] label {
    color:#cbd8e7 !important;
    font-weight:650 !important;
}
[data-testid="stSelectbox"] [data-baseweb="select"] > div,
[data-testid="stMultiSelect"] [data-baseweb="select"] > div {
    min-height:46px !important;
    background:linear-gradient(145deg,#17283c,#101c2b) !important;
    border:1px solid #34516d !important;
    border-radius:11px !important;
    box-shadow:inset 0 1px 0 rgba(255,255,255,.025),0 5px 15px rgba(0,0,0,.12) !important;
    transition:border-color .18s ease,box-shadow .18s ease !important;
}
[data-testid="stSelectbox"] [data-baseweb="select"] > div:hover,
[data-testid="stMultiSelect"] [data-baseweb="select"] > div:hover {
    border-color:#45cdaa !important;
    box-shadow:0 0 0 2px rgba(53,198,161,.09) !important;
}
[data-testid="stSelectbox"] [role="combobox"],
[data-testid="stMultiSelect"] [role="combobox"],
[data-testid="stSelectbox"] [data-baseweb="select"] span,
[data-testid="stMultiSelect"] [data-baseweb="select"] span {
    color:#edf5fc !important;
    -webkit-text-fill-color:#edf5fc !important;
}
[data-testid="stSelectbox"] svg,
[data-testid="stMultiSelect"] svg {
    fill:#54d9b1 !important;
    color:#54d9b1 !important;
}
[data-baseweb="popover"],
[data-baseweb="menu"],
[role="listbox"] {
    background:#101c2b !important;
    border:1px solid #34516d !important;
    border-radius:11px !important;
    box-shadow:0 16px 36px rgba(0,0,0,.42) !important;
}
[role="option"] {
    background:#101c2b !important;
    color:#dce7f3 !important;
    transition:background .14s ease,color .14s ease !important;
}
[role="option"]:hover,
[role="option"][aria-selected="true"] {
    background:rgba(35,181,139,.2) !important;
    color:#f3fff9 !important;
}
[data-testid="stTextInput"] input,
[data-testid="stNumberInput"] input,
[data-testid="stTextArea"] textarea {
    background:linear-gradient(145deg,#17283c,#101c2b) !important;
    border:1px solid #34516d !important;
    border-radius:11px !important;
    color:#edf5fc !important;
    -webkit-text-fill-color:#edf5fc !important;
    caret-color:#49d7ad !important;
    box-shadow:inset 0 1px 0 rgba(255,255,255,.025) !important;
}
[data-testid="stTextInput"] input::placeholder,
[data-testid="stTextArea"] textarea::placeholder {
    color:#8195ab !important;
    -webkit-text-fill-color:#8195ab !important;
}
[data-testid="stTextInput"] input:focus,
[data-testid="stNumberInput"] input:focus,
[data-testid="stTextArea"] textarea:focus {
    border-color:#42cda8 !important;
    box-shadow:0 0 0 2px rgba(53,198,161,.12) !important;
}
[data-testid="stNumberInput"] button {
    color:#a9f0d7 !important;
    background:#17283c !important;
    border-color:#34516d !important;
}
[data-testid="stSlider"] [data-baseweb="slider"] [role="slider"] {
    background:#43d1a8 !important;
    border:2px solid #d8fff1 !important;
    box-shadow:0 0 0 4px rgba(53,198,161,.14) !important;
}
[data-testid="stSlider"] [data-baseweb="slider"] > div > div {
    background:#35c6a1 !important;
}
[data-testid="stSlider"] [data-baseweb="slider"] > div {
    background:#263d53 !important;
}
[data-testid="stCheckbox"] label,
[data-testid="stRadio"] label {
    color:#dce7f3 !important;
}
[data-testid="stCheckbox"] input:checked + div,
[data-testid="stRadio"] input:checked + div {
    background-color:#25b88e !important;
    border-color:#52dfb6 !important;
}

/* Compact document-ingestion panel and refined native uploader */
.el-rag-intake {
    display:flex;
    align-items:center;
    gap:13px;
    margin:13px 0 9px;
    padding:13px 15px;
    border:1px solid #293f58;
    border-radius:13px;
    background:linear-gradient(112deg,rgba(21,39,59,.96),rgba(12,24,38,.96));
    box-shadow:0 8px 22px rgba(0,0,0,.12);
}
.el-rag-intake-icon {
    display:flex;
    align-items:center;
    justify-content:center;
    flex:0 0 38px;
    width:38px;
    height:38px;
    border:1px solid rgba(76,218,177,.27);
    border-radius:11px;
    color:#6ce7c1;
    background:linear-gradient(145deg,rgba(35,174,139,.2),rgba(14,83,79,.2));
    font-size:1.15rem;
    font-weight:800;
}
.el-rag-intake-copy { min-width:0; flex:1; }
.el-rag-intake-kicker { color:#51d8b2; font-size:.57rem; font-weight:850; letter-spacing:.16em; }
.el-rag-intake-title { color:#edf5fc; font-size:.88rem; font-weight:780; margin-top:3px; }
.el-rag-intake-subtitle { color:#8fa3b9; font-size:.66rem; line-height:1.45; margin-top:2px; }
.el-rag-format-list { display:flex; flex-wrap:wrap; justify-content:flex-end; gap:6px; }
.el-rag-format-pill { padding:5px 8px; border:1px solid rgba(92,124,154,.3); border-radius:7px; color:#b8c9da; background:rgba(6,16,27,.34); font-size:.57rem; font-weight:800; letter-spacing:.06em; }
[data-testid="stFileUploader"] {
    border:0 !important;
    border-radius:0 !important;
    padding:0 !important;
    background:transparent !important;
    box-shadow:none !important;
    margin:0 0 14px !important;
}
[data-testid="stFileUploader"] section[data-testid="stFileUploaderDropzone"],
[data-testid="stFileUploaderDropzone"] {
    display:flex !important;
    align-items:center !important;
    min-height:82px !important;
    height:auto !important;
    padding:11px 16px !important;
    border:1px dashed rgba(73,190,160,.52) !important;
    border-radius:12px !important;
    background:linear-gradient(110deg,rgba(18,38,57,.94),rgba(12,25,40,.94)) !important;
    transition:border-color .18s ease,background .18s ease,box-shadow .18s ease !important;
}
[data-testid="stFileUploader"] section[data-testid="stFileUploaderDropzone"] > div,
[data-testid="stFileUploaderDropzone"] > div {
    display:flex !important;
    align-items:center !important;
    justify-content:flex-start !important;
    gap:13px !important;
    min-height:unset !important;
    padding:0 !important;
}
[data-testid="stFileUploader"] section[data-testid="stFileUploaderDropzone"]:hover,
[data-testid="stFileUploaderDropzone"]:hover {
    border-color:#59dbb6 !important;
    background:linear-gradient(110deg,rgba(22,53,69,.97),rgba(13,31,47,.97)) !important;
    box-shadow:0 0 0 2px rgba(53,198,161,.07),0 8px 20px rgba(0,0,0,.12) !important;
}
[data-testid="stFileUploaderDropzone"] button {
    min-height:39px !important;
    padding:0 17px !important;
    border:1px solid rgba(82,211,173,.56) !important;
    border-radius:9px !important;
    color:#eafff7 !important;
    background:linear-gradient(110deg,#116d61,#168d78) !important;
    font-size:.72rem !important;
    font-weight:750 !important;
    box-shadow:none !important;
}
[data-testid="stFileUploaderDropzone"] button:hover {
    border-color:#70e9c5 !important;
    background:linear-gradient(110deg,#147d6d,#1ba98a) !important;
    box-shadow:0 5px 14px rgba(20,158,122,.17) !important;
}
[data-testid="stFileUploaderDropzone"] small,
[data-testid="stFileUploaderDropzone"] span,
[data-testid="stFileUploaderDropzone"] div {
    color:#a8bacd !important;
}
[data-testid="stFileUploaderDropzone"] small { font-size:.65rem !important; line-height:1.4 !important; }
[data-testid="stFileUploaderDropzone"] svg { color:#62dcb7 !important; fill:#62dcb7 !important; }
[data-testid="stFileUploader"] [data-testid="stFileUploaderFile"] {
    margin-top:8px !important;
    padding:8px 11px !important;
    border:1px solid #34516d !important;
    border-radius:9px !important;
    background:linear-gradient(145deg,#172b40,#102033) !important;
}
[data-testid="stFileUploader"] [data-testid="stFileUploaderFile"] button {
    color:#b9cbdc !important;
}
@media (max-width:700px) {
    .el-rag-intake { align-items:flex-start; flex-wrap:wrap; }
    .el-rag-format-list { width:100%; justify-content:flex-start; padding-left:51px; }
    [data-testid="stFileUploaderDropzone"] { min-height:76px !important; padding:9px 11px !important; }
}
[data-testid="stProgressBar"] > div > div > div {
    background:linear-gradient(90deg,#0d997b,#50dfb5) !important;
}

/* Branded graph fallback used when Plotly is not installed */
.el-chart-fallback {
    margin:7px 0 18px;
    padding:14px 16px 12px;
    border:1px solid #293f58;
    border-radius:14px;
    background:linear-gradient(145deg,rgba(15,27,42,.94),rgba(8,16,27,.92));
    box-shadow:0 10px 26px rgba(0,0,0,.14);
    overflow:hidden;
}
.el-fallback-bar-list { display:flex; flex-direction:column; gap:12px; padding:7px 2px 3px; }
.el-fallback-bar-row { display:grid; grid-template-columns:minmax(105px,1.05fr) minmax(90px,3fr) minmax(58px,.55fr); gap:12px; align-items:center; }
.el-fallback-bar-label { color:#bac9d9; font-size:.72rem; font-weight:650; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
.el-fallback-bar-track { height:11px; border-radius:20px; overflow:hidden; background:#1c3045; box-shadow:inset 0 1px 3px rgba(0,0,0,.35); }
.el-fallback-bar-fill { display:block; height:100%; min-width:2px; border-radius:20px; background:linear-gradient(90deg,#168d78,#47d9ad); box-shadow:0 0 12px rgba(53,198,161,.16); }
.el-fallback-bar-fill.negative { background:linear-gradient(90deg,#a94e65,#fa8291); box-shadow:0 0 12px rgba(250,130,145,.14); }
.el-fallback-bar-value { color:#edf5fc; font-size:.7rem; font-weight:750; text-align:right; font-variant-numeric:tabular-nums; white-space:nowrap; }
.el-fallback-vertical { height:220px; display:flex; align-items:flex-end; gap:7px; padding:14px 4px 26px; border-bottom:1px solid #31465d; background:repeating-linear-gradient(to top,transparent 0,transparent 43px,rgba(116,143,171,.12) 44px); }
.el-fallback-vertical-item { flex:1; min-width:4px; height:100%; display:flex; flex-direction:column; justify-content:flex-end; align-items:center; position:relative; }
.el-fallback-vertical-bar { width:min(100%,28px); min-width:4px; border-radius:7px 7px 2px 2px; background:linear-gradient(180deg,#52e0b5,#118b72); box-shadow:0 0 13px rgba(53,198,161,.12); }
.el-fallback-vertical-bar.negative { background:linear-gradient(180deg,#ff9aa5,#a9445a); }
.el-fallback-vertical-label { position:absolute; top:calc(100% + 8px); width:100%; text-align:center; color:#8499b0; font-size:.55rem; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
.el-fallback-chart-note { color:#71859c; font-size:.62rem; padding-top:9px; }
.el-fallback-line-svg { width:100%; height:auto; display:block; }
.el-fallback-line-grid { stroke:rgba(107,134,163,.18); stroke-width:1; }
.el-fallback-line-axis { fill:#879bb1; font-size:11px; font-family:Inter,Arial,sans-serif; }
.el-fallback-line-path { fill:none; stroke-width:3; stroke-linecap:round; stroke-linejoin:round; }
.el-fallback-line-area { opacity:.12; }
.el-chart-empty { border:1px dashed #34516d; border-radius:12px; padding:18px; color:#91a5bb; background:rgba(14,26,41,.55); }
@media (max-width:650px) {
    .el-fallback-bar-row { grid-template-columns:90px minmax(55px,1fr) 54px; gap:7px; }
    .el-fallback-bar-label { font-size:.64rem; }
    .el-fallback-bar-value { font-size:.63rem; }
    .el-chart-fallback { padding:10px; }
}

</style>
""", unsafe_allow_html=True)


RESULT_ACCENTS = ["#35c6a1", "#78a9ff", "#f2bd6b", "#b49bff", "#4ccfe0"]


def _result_label(value):
    label = str(value).replace("_", " ").strip()
    label = re.sub(r"\s+", " ", label)
    replacements = {
        "rsi 14": "RSI (14)",
        "ema 20": "EMA 20",
        "ema 50": "EMA 50",
        "data coverage pct": "Data Coverage",
        "market score": "Technical Score",
        "financial score": "Financial Score",
        "change pct": "Daily Change",
        "growth pct": "Growth",
        "roe pct": "ROE",
        "roce pct": "ROCE",
        "free cash flow": "Free Cash Flow",
    }
    return replacements.get(label.lower(), label.title())


def _format_result_value(column, value):
    if value is None:
        return "—"
    try:
        missing = pd.isna(value)
        if bool(missing):
            return "—"
    except (TypeError, ValueError):
        pass

    column_key = str(column).strip().lower()
    if isinstance(value, bool):
        return "Yes" if value else "No"

    if isinstance(value, (int, float)) and not isinstance(value, bool):
        number = float(value)
        if column_key.endswith("_pct") or "growth %" in column_key or "percent" in column_key:
            return f"{number:+,.2f}%" if "change" in column_key or "growth" in column_key else f"{number:,.2f}%"
        if column_key in {"close", "price", "current price", "latest price"}:
            return f"₹{number:,.2f}"
        if number.is_integer():
            return f"{number:,.0f}"
        return f"{number:,.2f}"

    if isinstance(value, (list, tuple, set)):
        return ", ".join(str(item) for item in value)

    return str(value)


def render_result_table(data, title="Research Results", subtitle=None, max_height=470):
    if not isinstance(data, pd.DataFrame) or data.empty:
        st.info("No result rows are available.")
        return

    frame = data.copy()
    headers = []
    for column in frame.columns:
        headers.append(f"<th>{escape(_result_label(column))}</th>")

    rows = []
    for row_index, row in frame.iterrows():
        cells = []
        for column in frame.columns:
            value = row[column]
            column_key = str(column).strip().lower()
            formatted = _format_result_value(column, value)
            safe_value = escape(formatted)
            cell_class = ""

            if isinstance(value, bool):
                cell_class = "el-cell-badge-cell"
                badge_class = "positive" if value else "muted"
                safe_value = f'<span class="el-cell-badge {badge_class}">{safe_value}</span>'
            elif column_key in {"market_signal", "signal", "status"}:
                normalized = str(value).strip().lower()
                badge_class = "positive" if any(token in normalized for token in ["strong", "bull", "success", "indexed", "positive"]) else "negative" if any(token in normalized for token in ["weak", "bear", "failed", "negative", "risk"]) else "neutral"
                safe_value = f'<span class="el-cell-badge {badge_class}">{safe_value}</span>'
            elif any(token in column_key for token in ["score", "coverage"]):
                if isinstance(value, (int, float)) and pd.notna(value):
                    safe_value = f'<span class="el-score-pill">{safe_value}</span>'
            elif "change" in column_key or "growth" in column_key:
                try:
                    numeric = float(value)
                    cell_class = "positive-value" if numeric > 0 else "negative-value" if numeric < 0 else ""
                except (TypeError, ValueError):
                    pass

            numeric_column = pd.api.types.is_numeric_dtype(frame[column])
            if numeric_column:
                cell_class = (cell_class + " numeric").strip()
            if column_key in {"company_name", "score_reasons", "strengths", "weaknesses"}:
                cell_class = (cell_class + " descriptive").strip()
            cells.append(f'<td class="{cell_class}">{safe_value}</td>')
        rows.append("<tr>" + "".join(cells) + "</tr>")

    subtitle_html = f'<div class="el-table-subtitle">{escape(str(subtitle))}</div>' if subtitle else ""
    html = f"""
    <div class="el-results-panel">
      <div class="el-results-panel-head">
        <div>
          <div class="el-results-eyebrow">EQUITYLENS · DATA OUTPUT</div>
          <div class="el-results-title">{escape(str(title))}</div>
          {subtitle_html}
        </div>
        <div class="el-results-count">{len(frame):,} ROWS</div>
      </div>
      <div class="el-table-scroll" style="max-height:{int(max_height)}px;">
        <table class="el-data-table">
          <thead><tr>{''.join(headers)}</tr></thead>
          <tbody>{''.join(rows)}</tbody>
        </table>
      </div>
    </div>
    """
    st.markdown(html, unsafe_allow_html=True)
    with st.expander("Open sortable and copyable data grid"):
        st.dataframe(frame, use_container_width=True, hide_index=True)


def _style_plotly_figure(fig, height=340, show_legend=True):
    fig.update_layout(
        height=height,
        autosize=True,
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(8,16,27,0.30)",
        font={"family": "Inter, ui-sans-serif, system-ui", "size": 11, "color": "#c4d1df"},
        margin={"l": 12, "r": 18, "t": 16, "b": 12},
        hoverlabel={"bgcolor": "#142438", "bordercolor": "#35c6a1", "font": {"color": "#f2f7fc"}},
        legend={"orientation": "h", "y": 1.12, "x": 0, "font": {"size": 10}, "bgcolor": "rgba(0,0,0,0)"},
        showlegend=show_legend,
    )
    fig.update_xaxes(
        showgrid=False,
        zeroline=False,
        linecolor="#2a4058",
        tickfont={"color": "#91a4ba", "size": 10},
        automargin=True,
    )
    fig.update_yaxes(
        showgrid=True,
        gridcolor="rgba(93,119,148,0.16)",
        zeroline=False,
        linecolor="#2a4058",
        tickfont={"color": "#91a4ba", "size": 10},
        automargin=True,
    )
    return fig


def _render_html_line_chart(frame, numeric_columns, title=None, height=340, y_axis_title=None):
    clean = frame[numeric_columns].apply(pd.to_numeric, errors="coerce").dropna(how="all")
    if clean.empty:
        st.markdown('<div class="el-chart-empty">No numeric series are available to chart.</div>', unsafe_allow_html=True)
        return

    max_points = 90
    if len(clean) > max_points:
        selected_indices = [round(index * (len(clean) - 1) / (max_points - 1)) for index in range(max_points)]
        clean = clean.iloc[selected_indices]

    values_matrix = clean.to_numpy(dtype=float)
    finite_values = values_matrix[pd.notna(values_matrix)]
    if len(finite_values) == 0:
        st.markdown('<div class="el-chart-empty">No numeric series are available to chart.</div>', unsafe_allow_html=True)
        return

    low = float(finite_values.min())
    high = float(finite_values.max())
    if high == low:
        high = low + 1.0

    width = 960
    chart_height = max(250, int(height))
    left, right, top, bottom = 66, 22, 22, 42
    plot_width = width - left - right
    plot_height = chart_height - top - bottom
    x_positions = [left + index * plot_width / max(1, len(clean) - 1) for index in range(len(clean))]

    def y_position(value):
        return top + (high - float(value)) * plot_height / (high - low)

    y_grid = []
    for tick_index in range(5):
        tick_value = high - tick_index * (high - low) / 4
        y = top + tick_index * plot_height / 4
        y_grid.append(
            f'<line class="el-fallback-line-grid" x1="{left}" y1="{y:.1f}" x2="{width-right}" y2="{y:.1f}" />'
            f'<text class="el-fallback-line-axis" x="{left-9}" y="{y+4:.1f}" text-anchor="end">{tick_value:,.2f}</text>'
        )

    x_grid = []
    tick_indexes = sorted(set([0, len(clean) // 2, len(clean) - 1]))
    index_labels = [str(value) for value in clean.index]
    for point_index in tick_indexes:
        x = x_positions[point_index]
        x_grid.append(
            f'<text class="el-fallback-line-axis" x="{x:.1f}" y="{chart_height-12}" text-anchor="middle">{escape(index_labels[point_index][:18])}</text>'
        )

    traces = []
    for series_index, column in enumerate(numeric_columns):
        series_values = pd.to_numeric(clean[column], errors="coerce").tolist()
        points = [
            (x_positions[index], y_position(value))
            for index, value in enumerate(series_values)
            if pd.notna(value)
        ]
        if not points:
            continue
        color = RESULT_ACCENTS[series_index % len(RESULT_ACCENTS)]
        point_string = " ".join(f"{x:.1f},{y:.1f}" for x, y in points)
        if series_index == 0 and len(points) > 1:
            area_string = f"{points[0][0]:.1f},{top + plot_height:.1f} " + point_string + f" {points[-1][0]:.1f},{top + plot_height:.1f}"
            traces.append(f'<polygon class="el-fallback-line-area" points="{area_string}" fill="{color}" />')
        traces.append(
            f'<polyline class="el-fallback-line-path" points="{point_string}" stroke="{color}"><title>{escape(_result_label(column))}</title></polyline>'
        )

    heading = f'<div class="el-chart-heading">{escape(str(title))}</div>' if title else ""
    axis_title = f'<text class="el-fallback-line-axis" x="{left}" y="13">{escape(str(y_axis_title))}</text>' if y_axis_title else ""
    legend = ""
    if len(numeric_columns) > 1:
        legend_items = []
        for index, column in enumerate(numeric_columns):
            color = RESULT_ACCENTS[index % len(RESULT_ACCENTS)]
            legend_items.append(f'<span style="display:inline-flex;align-items:center;gap:6px;margin-right:14px;color:#b8c8d8;font-size:11px;"><i style="display:inline-block;width:8px;height:8px;border-radius:50%;background:{color};"></i>{escape(_result_label(column))}</span>')
        legend = f'<div style="padding:3px 0 8px 62px;">{"".join(legend_items)}</div>'

    svg = (
        f'<svg class="el-fallback-line-svg" viewBox="0 0 {width} {chart_height}" role="img" aria-label="{escape(str(title or "Financial trend chart"))}">'
        f'{axis_title}{"".join(y_grid)}{"".join(x_grid)}{"".join(traces)}</svg>'
    )
    st.markdown(f'<div class="el-chart-fallback">{heading}{legend}{svg}</div>', unsafe_allow_html=True)


def _render_html_bar_chart(series, title=None, height=320, horizontal=True, value_suffix=""):
    series = pd.to_numeric(series, errors="coerce").dropna()
    if series.empty:
        st.markdown('<div class="el-chart-empty">No numeric values are available to chart.</div>', unsafe_allow_html=True)
        return

    series = series.sort_values(ascending=True).tail(18)
    labels = [_result_label(label) for label in series.index]
    values = [float(value) for value in series.tolist()]
    max_value = max((abs(value) for value in values), default=1.0) or 1.0
    heading = f'<div class="el-chart-heading">{escape(str(title))}</div>' if title else ""

    if horizontal:
        rows = []
        for label, value in zip(labels, values):
            width = max(1.5, abs(value) / max_value * 100)
            sign_class = "negative" if value < 0 else ""
            rows.append(
                f'<div class="el-fallback-bar-row" title="{escape(label)}: {value:,.2f}{escape(value_suffix)}">'
                f'<div class="el-fallback-bar-label">{escape(label)}</div>'
                f'<div class="el-fallback-bar-track"><span class="el-fallback-bar-fill {sign_class}" style="width:{width:.2f}%"></span></div>'
                f'<div class="el-fallback-bar-value">{value:,.2f}{escape(value_suffix)}</div></div>'
            )
        chart = f'<div class="el-fallback-bar-list">{"".join(rows)}</div>'
    else:
        step = max(1, len(labels) // 7)
        items = []
        for index, (label, value) in enumerate(zip(labels, values)):
            bar_height = max(2.0, abs(value) / max_value * 100)
            sign_class = "negative" if value < 0 else ""
            visible_label = escape(label[:10]) if index % step == 0 or index == len(labels) - 1 else ""
            items.append(
                f'<div class="el-fallback-vertical-item" title="{escape(label)}: {value:,.2f}{escape(value_suffix)}">'
                f'<span class="el-fallback-vertical-bar {sign_class}" style="height:{bar_height:.2f}%"></span>'
                f'<span class="el-fallback-vertical-label">{visible_label}</span></div>'
            )
        chart = f'<div class="el-fallback-vertical">{"".join(items)}</div>'

    st.markdown(f'<div class="el-chart-fallback">{heading}{chart}</div>', unsafe_allow_html=True)


def render_line_chart(data, title=None, height=340, y_axis_title=None):
    if not isinstance(data, pd.DataFrame) or data.empty:
        st.info("No chart data is available.")
        return

    frame = data.copy()
    numeric_columns = [column for column in frame.columns if pd.api.types.is_numeric_dtype(frame[column])]
    if not numeric_columns:
        st.info("No numeric series are available to chart.")
        return

    if title:
        st.markdown(f'<div class="el-chart-heading">{escape(str(title))}</div>', unsafe_allow_html=True)

    if go is None:
        _render_html_line_chart(frame, numeric_columns, title=None, height=height, y_axis_title=y_axis_title)
        return

    x_values = frame.index.astype(str).tolist()
    fig = go.Figure()
    for index, column in enumerate(numeric_columns):
        fig.add_trace(go.Scatter(
            x=x_values,
            y=pd.to_numeric(frame[column], errors="coerce"),
            mode="lines",
            name=_result_label(column),
            line={"color": RESULT_ACCENTS[index % len(RESULT_ACCENTS)], "width": 2.7},
            fill="tozeroy" if index == 0 and len(numeric_columns) == 1 else None,
            fillcolor="rgba(53,198,161,0.10)" if index == 0 and len(numeric_columns) == 1 else None,
            hovertemplate=f"%{{x}}<br><b>{escape(_result_label(column))}</b>: %{{y:,.2f}}<extra></extra>",
        ))

    fig.update_yaxes(title_text=y_axis_title)
    _style_plotly_figure(fig, height=height, show_legend=len(numeric_columns) > 1)
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False, "responsive": True})


def render_bar_chart(data, title=None, height=320, horizontal=True, value_suffix=""):
    if isinstance(data, pd.DataFrame):
        numeric_columns = [column for column in data.columns if pd.api.types.is_numeric_dtype(data[column])]
        if not numeric_columns:
            st.info("No numeric values are available to chart.")
            return
        series = data[numeric_columns[0]].copy()
        if title is None:
            title = _result_label(numeric_columns[0])
    elif isinstance(data, pd.Series):
        series = pd.to_numeric(data, errors="coerce")
    else:
        st.info("No chart data is available.")
        return

    series = pd.to_numeric(series, errors="coerce").dropna()
    if series.empty:
        st.info("No numeric values are available to chart.")
        return

    series = series.sort_values(ascending=True).tail(18)
    if title:
        st.markdown(f'<div class="el-chart-heading">{escape(str(title))}</div>', unsafe_allow_html=True)

    if go is None:
        _render_html_bar_chart(series, title=None, height=height, horizontal=horizontal, value_suffix=value_suffix)
        return

    labels = [_result_label(label) for label in series.index]
    values = series.astype(float).tolist()
    colors = ["#35c6a1" if value >= 0 else "#ff7e8e" for value in values]

    fig = go.Figure()
    if horizontal:
        fig.add_trace(go.Bar(
            x=values,
            y=labels,
            orientation="h",
            marker={"color": colors, "line": {"width": 0}},
            text=[f"{value:,.2f}{value_suffix}" for value in values],
            textposition="outside",
            cliponaxis=False,
            hovertemplate="<b>%{y}</b><br>%{x:,.2f}" + value_suffix + "<extra></extra>",
        ))
        fig.update_yaxes(autorange="reversed")
    else:
        fig.add_trace(go.Bar(
            x=labels,
            y=values,
            marker={"color": colors, "line": {"width": 0}},
            hovertemplate="<b>%{x}</b><br>%{y:,.2f}" + value_suffix + "<extra></extra>",
        ))
    fig.update_layout(barmode="relative", bargap=0.34)
    _style_plotly_figure(fig, height=height, show_legend=False)
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False, "responsive": True})


def render_key_value_cards(items, columns=3):
    cleaned = [(str(key).replace("_", " ").title(), value) for key, value in items if value is not None and str(value).strip()]
    if not cleaned:
        return
    card_html = []
    for label, value in cleaned:
        card_html.append(
            f'<div class="el-detail-card"><div class="el-detail-label">{escape(label)}</div><div class="el-detail-value">{escape(str(value))}</div></div>'
        )
    st.markdown(f'<div class="el-detail-grid" style="--detail-columns:{max(1, int(columns))};">{"".join(card_html)}</div>', unsafe_allow_html=True)


def render_evidence_text(text_value):
    content = escape(str(text_value or "No extracted text is available."))
    st.markdown(f'<div class="el-evidence-text">{content}</div>', unsafe_allow_html=True)

st.session_state.setdefault("dashboard_section", "Technical Screener")
st.session_state.setdefault("top_nav_selected", st.session_state["dashboard_section"])


def select_dashboard_section(section_name):
    st.session_state["dashboard_section"] = section_name
    st.session_state["top_nav_selected"] = section_name


def sync_top_navigation_from_sidebar():
    st.session_state["top_nav_selected"] = st.session_state["dashboard_section"]


st.markdown("""
<div class="el-top-brand" style="opacity:1 !important; filter:none !important;">
  <div class="el-brand-mark" style="opacity:1 !important; color:#05241d !important; background:linear-gradient(145deg,#75ffda,#16c99a) !important; box-shadow:0 0 0 1px rgba(140,255,225,.5),0 8px 28px rgba(37,196,155,.42) !important;">EL</div>
  <div style="opacity:1 !important; filter:none !important;">
    <div class="el-brand-name" style="color:#ffffff !important; -webkit-text-fill-color:#ffffff !important; opacity:1 !important; filter:none !important; text-shadow:0 2px 18px rgba(0,0,0,.35) !important;">EquityLens <span style="color:#55edbf !important; -webkit-text-fill-color:#55edbf !important;">AI</span></div>
    <div class="el-brand-subtitle" style="color:#d5e2ef !important; -webkit-text-fill-color:#d5e2ef !important; opacity:1 !important;">FINANCIAL INTELLIGENCE PLATFORM</div>
  </div>
  <div class="el-topbar-status" style="color:#b7c8d9 !important; opacity:1 !important;"><span class="el-status-dot"></span> RESEARCH WORKSPACE</div>
</div>
""", unsafe_allow_html=True)

search_col, source_col = st.columns([3.2, 1.15], gap="medium")
with search_col:
    with st.form("global_company_search", clear_on_submit=False):
        search_input_col, search_button_col = st.columns([5, 1])
        with search_input_col:
            quick_company_search = st.text_input(
                "Search company or NSE symbol",
                placeholder="Search company or NSE symbol  ·  e.g. INFY, TCS, RELIANCE",
                key="top_search_symbol",
                label_visibility="collapsed",
            )
        with search_button_col:
            quick_search_submitted = st.form_submit_button("Analyze Company", type="primary", use_container_width=True)
    if quick_search_submitted:
        if quick_company_search.strip():
            st.session_state["dashboard_section"] = "Company Research"
            st.session_state["top_nav_selected"] = "Company Research"
            st.session_state["company_research_input"] = quick_company_search.strip().upper()
            st.session_state["run_company_research"] = True
            st.rerun()
        else:
            st.warning("Enter a company name or NSE symbol.")
with source_col:
    st.markdown("""
    <div class="el-source-status">
      <div class="el-source-label">MARKET DATA</div>
      <div class="el-source-value">Yahoo Finance <span>·</span> NSE equities</div>
      <div class="el-source-note">Provider availability may vary</div>
    </div>
    """, unsafe_allow_html=True)

nav_sections = [
    ("Technical Screener", "TECHNICAL SCREENING"),
    ("Financial Strength", "FINANCIAL ANALYSIS"),
    ("Company Research", "COMPANY INTELLIGENCE"),
    ("Earnings Intelligence", "EARNINGS MONITORING"),
]

with st.container(border=True):
    nav_columns = st.columns([1.05, 1.05, 1.25, 1.2], gap="small")
    for nav_column, (section_name, section_label) in zip(nav_columns, nav_sections):
        with nav_column:
            nav_column.button(
                section_label,
                key=f"top_nav_{section_name.lower().replace(' ', '_')}",
                type="primary" if st.session_state["top_nav_selected"] == section_name else "secondary",
                use_container_width=True,
                on_click=select_dashboard_section,
                args=(section_name,),
            )

if "copilot_messages" not in st.session_state:
    st.session_state["copilot_messages"] = []


def submit_copilot_question():
    question = st.session_state.get("copilot_question", "").strip()
    if question:
        st.session_state["copilot_pending_question"] = question
        st.session_state["copilot_question"] = ""


st.sidebar.markdown("""
<div class="el-sidebar-brand">
  <div class="el-sidebar-logo">EL</div>
  <div><div class="el-sidebar-title">EquityLens <span>AI</span></div><div class="el-sidebar-subtitle">FINANCIAL INTELLIGENCE</div></div>
</div>
<div class="el-sidebar-section">MARKET INTELLIGENCE</div>
""", unsafe_allow_html=True)

section = st.sidebar.radio(
    "Choose Section",
    [
        "Technical Screener",
        "Financial Strength",
        "Company Research",
        "Earnings Intelligence",
    ],
    key="dashboard_section",
    label_visibility="collapsed",
    on_change=sync_top_navigation_from_sidebar,
)

st.sidebar.markdown("""
<div class="el-sidebar-section">AI &amp; REPORTS</div>
<div class="el-sidebar-hint">Finance Copilot · Financial Report RAG</div>
<div class="el-sidebar-section">PORTFOLIO &amp; RESEARCH</div>
<div class="el-sidebar-hint">Watchlist · Peer Comparison</div>
<div class="el-sidebar-section">WORKSPACE SETTINGS</div>
""", unsafe_allow_html=True)
st.sidebar.divider()

scan_limit = st.sidebar.selectbox(
    "Stocks to Scan",
    [10, 25, 50],
    index=0,
)

st.sidebar.caption(
    "Larger scans take longer because market data is fetched "
    "from Yahoo Finance."
)

if section == "Technical Screener":

    st.sidebar.subheader("Technical Filters")

    screener_type = st.sidebar.selectbox(
        "Select Screener",
        [
            "All Scanned Stocks",
            "Momentum Stocks",
            "Breakout Stocks",
            "Volume Breakout Stocks",
            "Custom Screener",
        ],
    )

    if screener_type == "Custom Screener":

        st.sidebar.markdown("### Price Range")

        min_price = st.sidebar.number_input(
            "Minimum Price (₹)",
            min_value=0.0,
            value=100.0,
        )

        max_price = st.sidebar.number_input(
            "Maximum Price (₹)",
            min_value=0.0,
            value=5000.0,
        )

        st.sidebar.markdown("### RSI Range")

        min_rsi = st.sidebar.slider(
            "Minimum RSI",
            0,
            100,
            50,
        )

        max_rsi = st.sidebar.slider(
            "Maximum RSI",
            0,
            100,
            70,
        )

        min_volume_ratio = st.sidebar.slider(
            "Minimum Volume Ratio",
            0.0,
            5.0,
            1.2,
        )

        min_score = st.sidebar.slider(
            "Minimum Technical Score",
            0,
            100,
            60,
        )

        market_signal_filter = st.sidebar.selectbox(
            "Market Signal",
            ["All", "Strong", "Moderate", "Weak"],
        )

        momentum_filter = st.sidebar.selectbox(
            "Momentum Signal",
            ["Any", "Yes", "No"],
        )

        breakout_filter = st.sidebar.selectbox(
            "Breakout Signal",
            ["Any", "Yes", "No"],
        )

        volume_breakout_filter = st.sidebar.selectbox(
            "Volume Breakout Signal",
            ["Any", "Yes", "No"],
        )

        above_ema20 = st.sidebar.checkbox(
            "Price above EMA 20",
            value=True,
        )

        above_ema50 = st.sidebar.checkbox(
            "Price above EMA 50",
            value=False,
        )
    st.sidebar.divider()
    st.sidebar.subheader("Ranking Options")

    sort_by = st.sidebar.selectbox(
        "Sort Results By",
        [
            "market_score",
            "volume_ratio",
            "change_pct",
            "close",
            "rsi_14",
        ],
        format_func=lambda value: {
            "market_score": "Technical Score",
            "volume_ratio": "Volume Ratio",
            "change_pct": "Daily Change",
            "close": "Stock Price",
            "rsi_14": "RSI",
        }[value],
    )

    sort_ascending = st.sidebar.checkbox(
        "Ascending Order",
        value=False,
    )

if section != "Earnings Intelligence":
    scan_button = st.sidebar.button(
        "🔍 Scan Market",
        type="primary",
        use_container_width=True,
    )
else:
    scan_button = False

@st.cache_data
def get_company_mapping():

    try:
        universe = load_market_universe()

        return dict(
            zip(
                universe["SYMBOL"],
                universe["NAME"],
            )
        )

    except Exception as error:
        print(f"Company mapping error: {error}")
        return {}

@st.cache_data(ttl=300)
def fetch_historical_stock_data(symbol):

    ticker = str(symbol).strip().upper()

    if not ticker.endswith(".NS"):
        ticker = ticker + ".NS"

    try:
        history = yf.download(
            ticker,
            period="6mo",
            interval="1d",
            auto_adjust=True,
            progress=False,
        )

    except Exception as error:
        print(f"Historical data error for {ticker}: {error}")
        return pd.DataFrame()

    if history.empty:
        return pd.DataFrame()

    if isinstance(history.columns, pd.MultiIndex):

        for level in range(history.columns.nlevels):

            level_values = [
                str(value).lower()
                for value in history.columns.get_level_values(level)
            ]

            if "close" in level_values:
                history.columns = history.columns.get_level_values(level)
                break

    history = history.copy()

    history.columns = [
        str(column).lower()
        for column in history.columns
    ]

    if "close" not in history.columns:
        return pd.DataFrame()

    history["ema_20"] = (
        history["close"]
        .ewm(span=20, adjust=False)
        .mean()
    )

    history["ema_50"] = (
        history["close"]
        .ewm(span=50, adjust=False)
        .mean()
    )

    delta = history["close"].diff()

    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)

    average_gain = gain.ewm(
        alpha=1 / 14,
        min_periods=14,
        adjust=False,
    ).mean()

    average_loss = loss.ewm(
        alpha=1 / 14,
        min_periods=14,
        adjust=False,
    ).mean()

    relative_strength = average_gain / average_loss

    history["rsi_14"] = 100 - (100 / (1 + relative_strength))

    history.loc[
        (average_loss == 0) & (average_gain > 0),
        "rsi_14",
    ] = 100

    history.loc[
        (average_gain == 0) & (average_loss > 0),
        "rsi_14",
    ] = 0

    history.loc[
        (average_gain == 0) & (average_loss == 0),
        "rsi_14",
    ] = 50

    return history.dropna(
        subset=["close", "ema_20", "ema_50"]
    )
main_col, insight_col = st.columns([2.15, 1], gap="large")

with main_col:
    st.markdown("""
    <div class="el-page-heading">
      <div class="el-eyebrow">NSE MARKET INTELLIGENCE</div>
      <div class="el-page-title">Market Intelligence Dashboard</div>
      <div class="el-page-description">A unified workspace for technical screening, financial analysis, company research and earnings intelligence.</div>
    </div>
    """, unsafe_allow_html=True)
    if scan_button:

        if section == "Technical Screener":

            with st.spinner(
                "Scanning market and calculating technical indicators..."
            ):

                try:
                    results = scan_market(
                        limit=scan_limit
                    )

                    st.session_state["market_results"] = results

                    st.session_state.pop(
                        "financial_results",
                        None,
                    )

                except Exception as error:
                    st.error(f"Market scanning failed: {error}")

        elif section == "Financial Strength":

            with st.spinner(
                "Scanning stocks and evaluating financial strength..."
            ):

                try:
                    market_results = scan_market(
                        limit=scan_limit
                    )

                    if market_results.empty:

                        st.session_state["financial_results"] = pd.DataFrame()

                    else:

                        financial_results = screen_financial_strength(
                            market_results,
                            limit=scan_limit,
                        )

                        st.session_state[
                            "financial_results"
                        ] = financial_results

                except Exception as error:
                    st.error(f"Financial screening failed: {error}")
    snapshot = st.session_state.get("market_results")
    if isinstance(snapshot, pd.DataFrame) and not snapshot.empty:
        scanned_count = len(snapshot)
        if "change_pct" in snapshot.columns and "symbol" in snapshot.columns:
            moves = snapshot[["symbol", "change_pct"]].copy()
            moves["change_pct"] = pd.to_numeric(moves["change_pct"], errors="coerce")
            moves = moves.dropna(subset=["change_pct"])
            top_gainer = moves.sort_values("change_pct", ascending=False).iloc[0] if not moves.empty else None
            top_loser = moves.sort_values("change_pct", ascending=True).iloc[0] if not moves.empty else None
            average_change = moves["change_pct"].mean() if not moves.empty else float("nan")
        else:
            top_gainer = None
            top_loser = None
            average_change = float("nan")
        top_gainer_symbol = str(top_gainer["symbol"]) if top_gainer is not None else "—"
        top_gainer_change = f"{float(top_gainer['change_pct']):+.2f}%" if top_gainer is not None else "No change data"
        top_loser_symbol = str(top_loser["symbol"]) if top_loser is not None else "—"
        top_loser_change = f"{float(top_loser['change_pct']):+.2f}%" if top_loser is not None else "No change data"
    else:
        scanned_count = 0
        average_change = float("nan")
        top_gainer_symbol = "—"
        top_gainer_change = "Awaiting market scan"
        top_loser_symbol = "—"
        top_loser_change = "Awaiting market scan"

    average_display = f"{average_change:+.2f}%" if pd.notna(average_change) else "—"
    scanned_display = f"{scanned_count:,}" if scanned_count else "—"
    average_foot = f"Across {scanned_count:,} scanned stocks" if scanned_count else "Run a scan to populate"
    gainer_foot = top_gainer_change if scanned_count else "Awaiting market scan"
    loser_foot = top_loser_change if scanned_count else "Awaiting market scan"
    average_class = "positive" if pd.notna(average_change) and average_change >= 0 else "negative" if pd.notna(average_change) else ""
    st.markdown(f"""
    <div class="el-kpi-grid">
      <div class="el-kpi-card"><div class="el-kpi-label">Average daily change</div><div class="el-kpi-value">{escape(average_display)}</div><div class="el-kpi-foot {average_class}">{escape(average_foot)}</div></div>
      <div class="el-kpi-card"><div class="el-kpi-label">Top gainer</div><div class="el-kpi-value">{escape(top_gainer_symbol)}</div><div class="el-kpi-foot positive">{escape(gainer_foot)}</div></div>
      <div class="el-kpi-card"><div class="el-kpi-label">Top loser</div><div class="el-kpi-value">{escape(top_loser_symbol)}</div><div class="el-kpi-foot negative">{escape(loser_foot)}</div></div>
      <div class="el-kpi-card"><div class="el-kpi-label">Stocks scanned</div><div class="el-kpi-value">{escape(scanned_display)}</div><div class="el-kpi-foot">{'Current market snapshot' if scanned_count else 'No scan loaded yet'}</div></div>
    </div>
    """, unsafe_allow_html=True)

    if section == "Technical Screener":

        if "market_results" not in st.session_state:

            st.markdown("""
            <div class="el-empty-state">
              <div class="el-empty-eyebrow">WORKSPACE READY · AWAITING YOUR FIRST SCAN</div>
              <div class="el-empty-title">Your market intelligence starts here.</div>
              <div class="el-empty-copy">Run a focused NSE scan to surface momentum, breakout and volume signals. Your results will appear here with technical scores, trend indicators and supporting analysis.</div>
              <div class="el-empty-steps">
                <div class="el-empty-step"><span class="el-step-no">01 / SCAN</span><span class="el-step-title">Choose your universe</span><span class="el-step-copy">Select the scan size and screener type from the left panel.</span></div>
                <div class="el-empty-step"><span class="el-step-no">02 / REVIEW</span><span class="el-step-title">Inspect market signals</span><span class="el-step-copy">Compare momentum, RSI, EMA trends and technical scores.</span></div>
                <div class="el-empty-step"><span class="el-step-no">03 / RESEARCH</span><span class="el-step-title">Go deeper with AI</span><span class="el-step-copy">Use Finance Copilot and indexed reports to investigate companies.</span></div>
              </div>
            </div>
            """, unsafe_allow_html=True)

        else:

            results = st.session_state["market_results"]

            if results.empty:

                st.warning(
                    "No market data was retrieved."
                )

            else:

                company_mapping = get_company_mapping()

                results = results.copy()

                clean_symbols = (
                    results["symbol"]
                    .astype(str)
                    .str.replace(".NS", "", regex=False)
                )

                results["company_name"] = (
                    clean_symbols
                    .map(company_mapping)
                    .fillna("Company name unavailable")
                )
                if screener_type == "Momentum Stocks":

                    filtered = results[
                        results["momentum"] == True
                    ].copy()

                elif screener_type == "Breakout Stocks":

                    filtered = results[
                        results["breakout"] == True
                    ].copy()

                elif screener_type == "Volume Breakout Stocks":

                    filtered = results[
                        results["volume_breakout"] == True
                    ].copy()

                elif screener_type == "Custom Screener":

                    if min_price > max_price:
                        st.error(
                            "Minimum price cannot exceed maximum price."
                        )
                        filtered = pd.DataFrame()

                    elif min_rsi > max_rsi:
                        st.error(
                            "Minimum RSI cannot exceed maximum RSI."
                        )
                        filtered = pd.DataFrame()

                    else:

                        custom_input = results.drop(
                            columns=[
                                "rank",
                                "market_score",
                                "market_signal",
                                "score_reasons",
                            ],
                            errors="ignore",
                        )

                        filtered = apply_custom_filters(
                            custom_input,
                            min_price=min_price,
                            max_price=max_price,
                            min_rsi=min_rsi,
                            max_rsi=max_rsi,
                            min_volume_ratio=min_volume_ratio,
                            min_score=min_score,
                            market_signal=(
                                None
                                if market_signal_filter == "All"
                                else market_signal_filter
                            ),
                            momentum=(
                                None
                                if momentum_filter == "Any"
                                else momentum_filter == "Yes"
                            ),
                            breakout=(
                                None
                                if breakout_filter == "Any"
                                else breakout_filter == "Yes"
                            ),
                            volume_breakout=(
                                None
                                if volume_breakout_filter == "Any"
                                else volume_breakout_filter == "Yes"
                            ),
                            above_ema20=above_ema20,
                            above_ema50=above_ema50,
                            sort_by=sort_by,
                            ascending=sort_ascending,
                        )

                else:

                    filtered = results.copy()

                if (
                    not filtered.empty
                    and screener_type != "Custom Screener"
                ):

                    filtered = filtered.sort_values(
                        by=sort_by,
                        ascending=sort_ascending,
                    ).reset_index(drop=True)

                st.header(
                    "Technical Market Screener"
                )

                col1, col2, col3, col4, col5 = st.columns(5)

                col1.metric(
                    "Stocks Scanned",
                    len(results),
                )

                col2.metric(
                    "Matching Stocks",
                    len(filtered),
                )

                col3.metric(
                    "Average Technical Score",
                    round(
                        results["market_score"].mean(),
                        2,
                    ),
                )

                col4.metric(
                    "Highest Technical Score",
                    int(
                        results["market_score"].max()
                    ),
                )

                col5.metric(
                    "Strong Signals",
                    int(
                        (results["market_signal"] == "Strong").sum()
                    ),
                )

                st.divider()

                st.subheader(
                    f"{screener_type} Results"
                )

                if filtered.empty:

                    st.warning(
                        "No stocks match the selected conditions."
                    )

                else:

                    display_columns = [
                        "rank",
                        "symbol",
                        "company_name",
                        "date",
                        "close",
                        "change_pct",
                        "ema_20",
                        "ema_50",
                        "rsi_14",
                        "volume_ratio",
                        "market_score",
                        "market_signal",
                        "score_reasons",
                        "momentum",
                        "breakout",
                        "volume_breakout",
                    ]

                    available_columns = [
                        column
                        for column in display_columns
                        if column in filtered.columns
                    ]

                    render_result_table(
                        filtered[available_columns],
                        title=f"{screener_type} · Stock Results",
                        subtitle="Technical indicators, momentum signals and ranking metrics.",
                        max_height=520,
                    )

                    if {"symbol", "market_score"}.issubset(filtered.columns):
                        render_bar_chart(
                            filtered.set_index("symbol")["market_score"].sort_values(ascending=True).tail(10),
                            title="Top Technical Scores",
                            height=330,
                            horizontal=True,
                        )

                    st.download_button(
                        "📥 Download Results as CSV",
                        data=filtered.to_csv(index=False),
                        file_name="equitylens_market_screener.csv",
                        mime="text/csv",
                    )

                    st.divider()

                    st.header(
                        "📊 Stock Technical Analysis"
                    )

                    selected_symbol = st.selectbox(
                        "Select a stock to analyze",
                        filtered["symbol"].tolist(),
                    )

                    stock_data = filtered[
                        filtered["symbol"] == selected_symbol
                    ].iloc[0]

                    st.subheader(
                        f"{selected_symbol} — "
                        f"{stock_data['company_name']}"
                    )

                    detail_col1, detail_col2, detail_col3, detail_col4 = (
                        st.columns(4)
                    )

                    detail_col1.metric(
                        "Latest Price",
                        f"₹{stock_data['close']:.2f}",
                    )

                    detail_col2.metric(
                        "Daily Change",
                        f"{stock_data['change_pct']:.2f}%",
                    )

                    detail_col3.metric(
                        "Technical Score",
                        int(stock_data["market_score"]),
                    )

                    detail_col4.metric(
                        "Market Signal",
                        stock_data["market_signal"],
                    )

                    st.info(
                        f"Score explanation: {stock_data['score_reasons']}"
                    )

                    with st.spinner(
                        f"Fetching 6 months of data for {selected_symbol}..."
                    ):

                        historical = fetch_historical_stock_data(
                            selected_symbol
                        )

                    if historical.empty:

                        st.warning(
                            "Historical chart data is unavailable "
                            "for this stock."
                        )

                    else:


                        st.subheader(
                            "Price and Trend Indicators"
                        )

                        price_chart = historical[
                            [
                                "close",
                                "ema_20",
                                "ema_50",
                            ]
                        ]

                        render_line_chart(
                            price_chart,
                            title="Price and Trend Indicators",
                            height=350,
                            y_axis_title="Price (₹)",
                        )

                        st.caption(
                            "Close = historical closing price | "
                            "EMA 20 = short-term trend | "
                            "EMA 50 = medium-term trend"
                        )

                        st.subheader(
                            "Relative Strength Index (RSI 14)"
                        )

                        render_line_chart(
                            historical[["rsi_14"]],
                            title="Relative Strength Index · 14 periods",
                            height=260,
                            y_axis_title="RSI",
                        )

                        st.caption(
                            "RSI above 70 may indicate overbought conditions. "
                            "RSI below 30 may indicate oversold conditions. "
                            "These are not standalone trading signals."
                        )
                        if "volume" in historical.columns:

                            st.subheader(
                                "Historical Trading Volume"
                            )

                            render_bar_chart(
                                historical["volume"].tail(30),
                                title="Recent Trading Volume · 30 sessions",
                                height=280,
                                horizontal=False,
                            )
                    st.subheader(
                        "Technical Signals"
                    )

                    signals = []

                    if stock_data["momentum"]:
                        signals.append("Momentum detected")

                    if stock_data["breakout"]:
                        signals.append("Breakout detected")

                    if stock_data["volume_breakout"]:
                        signals.append("Volume breakout detected")

                    if not signals:
                        signals.append("No active technical signals")

                    for signal in signals:
                        st.write(f"• {signal}")

    elif section == "Financial Strength":

        st.header(
            "🏦 Financial Strength Screener"
        )

        st.caption(
            "Ranks scanned stocks using EquityLens AI's "
            "existing financial analysis pipeline."
        )

        if "financial_results" not in st.session_state:

            st.info(
                "Click 'Scan Market' to retrieve stocks and "
                "evaluate their financial strength."
            )

        else:

            financial_results = st.session_state[
                "financial_results"
            ]

            if financial_results.empty:

                st.warning(
                    "No financial analysis results were generated."
                )

            else:

                col1, col2, col3 = st.columns(3)

                col1.metric(
                    "Stocks Evaluated",
                    len(financial_results),
                )

                col2.metric(
                    "Average Financial Score",
                    round(
                        financial_results["financial_score"].mean(),
                        2,
                    ),
                )

                col3.metric(
                    "Highest Financial Score",
                    round(
                        financial_results["financial_score"].max(),
                        2,
                    ),
                )

                st.divider()

                st.subheader(
                    "Financial Strength Rankings"
                )

                render_result_table(
                    financial_results,
                    title="Financial Strength Rankings",
                    subtitle="Rankings across growth, profitability, returns, leverage, liquidity and cash flow.",
                    max_height=520,
                )

                if {"symbol", "financial_score"}.issubset(financial_results.columns):
                    render_bar_chart(
                        financial_results.set_index("symbol")["financial_score"].head(10),
                        title="Top Financial Strength Scores",
                        height=340,
                        horizontal=True,
                    )

                st.download_button(
                    "📥 Download Financial Rankings",
                    data=financial_results.to_csv(index=False),
                    file_name="equitylens_financial_strength.csv",
                    mime="text/csv",
                )

                st.divider()


                selected_symbol = st.selectbox(
                    "Select Stock for Financial Review",
                    financial_results["symbol"].tolist(),
                )

                selected_data = financial_results[
                    financial_results["symbol"] == selected_symbol
                ].iloc[0]

                st.subheader(
                    f"{selected_symbol} — "
                    f"{selected_data['company_name']}"
                )

                financial_col1, financial_col2 = st.columns(2)

                financial_col1.metric(
                    "Financial Strength Score",
                    selected_data["financial_score"],
                )

                financial_col2.metric(
                    "Data Coverage",
                    f"{selected_data['data_coverage_pct']}%",
                )

                st.write(
                    "**Strengths:**",
                    selected_data["strengths"],
                )

                st.write(
                    "**Weaknesses:**",
                    selected_data["weaknesses"],
                )

                st.subheader(
                    "Category Scores"
                )

                category_columns = [
                    "growth_score",
                    "profitability_score",
                    "returns_score",
                    "leverage_score",
                    "liquidity_score",
                    "cash_flow_score",
                ]

                available_category_columns = [
                    column
                    for column in category_columns
                    if column in financial_results.columns
                ]

                if available_category_columns:

                    category_data = selected_data[
                        available_category_columns
                    ]

                    render_bar_chart(
                        category_data,
                        title="Selected Company · Category Score Breakdown",
                        height=310,
                        horizontal=True,
                    )

                else:

                    st.info(
                        "Category-level scores are not available."
                    )
    elif section == "Company Research":

        st.header("Company Research")

        symbol = st.text_input(
            "Enter NSE Stock Symbol",
            placeholder="INFY or TCS",
            key="company_research_input",
        ).strip().upper()

        frequency = st.selectbox(
            "Financial Data Frequency",
            ["annual", "quarterly"],
        )
        st.subheader("Company Watchlist")

        watchlist_symbol = st.text_input(
            "Add NSE Symbol to Watchlist",
            placeholder="INFY or TCS",
            key="watchlist_add_symbol",
        ).strip().upper()

        if st.button("Add to Watchlist", key="watchlist_add_button"):
            if not watchlist_symbol:
                st.warning("Enter a stock symbol.")
            elif add_company(watchlist_symbol):
                st.success(f"{watchlist_symbol} added.")
            else:
                st.info("Symbol is already in watchlist.")

        watchlist = load_watchlist()

        if watchlist:
            for watch_symbol in watchlist:
                watch_col1, watch_col2 = st.columns([3, 1])
                watch_col1.write(watch_symbol)

                if watch_col2.button("Remove", key=f"remove_watchlist_{watch_symbol}"):
                    remove_company(watch_symbol)
                    st.rerun()
        else:
            st.caption("Your watchlist is empty.")

        st.divider()

        auto_analyze_company = st.session_state.pop("run_company_research", False)

        if auto_analyze_company:

            if not symbol:
                st.warning("Enter a stock symbol.")

            else:
                try:
                    with st.spinner("Fetching company data and analyzing financials..."):

                        data = fetch_company_financial_data(
                            symbol,
                            frequency=frequency,
                            historical_period="5y",
                        )

                        data = process_financial_data(data)

                    valuation_data = fetch_valuation_data(symbol)

                    st.session_state["company_research_data"] = data
                    st.session_state["company_valuation_data"] = valuation_data
                    st.session_state["company_research_symbol"] = symbol

                except Exception as error:
                    st.error(f"Research failed: {error}")

        if "company_research_data" in st.session_state:

            data = st.session_state["company_research_data"]

            st.subheader("Company Profile")

            profile = data.get("profile", {})

            profile_items = list(profile.items())
            render_key_value_cards(profile_items, columns=3)

            growth = data.get("growth_analysis")
            health = data.get("financial_health_analysis")
            cash_flow = data.get("cash_flow_analysis")

            def format_crore(value):
                if pd.isna(value):
                    return "N/A"
                return f"₹{float(value) / 10000000:,.2f} Cr"

            st.subheader("Stock Valuation Analysis")
            st.caption("Market valuation metrics sourced from Yahoo Finance.")
            st.caption(
                "Market valuation indicators from Yahoo Finance. Multiples vary by sector and business model; these metrics are not standalone buy or sell signals."
            )

            valuation = st.session_state.get("company_valuation_data", {})
            if valuation.get("error"):
                st.warning(f"Valuation data could not be retrieved: {valuation['error']}")
            elif valuation:
                def valuation_number(value, suffix="", decimals=2):
                    if value is None or pd.isna(value):
                        return "N/A"
                    return f"{float(value):,.{decimals}f}{suffix}"

                def valuation_crore(value):
                    if value is None or pd.isna(value):
                        return "N/A"
                    return f"₹{float(value) / 10000000:,.2f} Cr"

                val_cols = st.columns(4)
                val_cols[0].metric("Current Price", valuation_number(valuation.get("current_price"), " ₹"))
                val_cols[1].metric("Trailing P/E", valuation_number(valuation.get("trailing_pe")))
                val_cols[2].metric("Forward P/E", valuation_number(valuation.get("forward_pe")))
                val_cols[3].metric("Price / Book", valuation_number(valuation.get("price_to_book")))

                val_cols2 = st.columns(3)
                val_cols2[0].metric("Earnings Yield", valuation_number(valuation.get("earnings_yield_pct"), "%"))
                val_cols2[1].metric("Market Capitalization", valuation_crore(valuation.get("market_cap")))
                val_cols2[2].metric("Sector", valuation.get("sector") or "Unavailable")

                low = valuation.get("fifty_two_week_low")
                high = valuation.get("fifty_two_week_high")
                price = valuation.get("current_price")
                if all(isinstance(v, (int, float)) and pd.notna(v) for v in [low, high, price]) and high > low:
                    range_position = (price - low) / (high - low) * 100
                    st.write(f"**52-week price range:** ₹{low:,.2f} – ₹{high:,.2f}")
                    st.progress(max(0.0, min(1.0, range_position / 100)))
                    st.caption(f"Current price is about {range_position:.1f}% of the way from the 52-week low to high. This is price-range context, not historical valuation. ")

                pe = valuation.get("trailing_pe")
                pb = valuation.get("price_to_book")
                valuation_signals = []
                if isinstance(pe, (int, float)) and pd.notna(pe) and pe > 0:
                    if pe < 15:
                        valuation_signals.append("Trailing P/E is relatively low under a broad screening threshold; check sector norms, earnings quality, and growth.")
                    elif pe <= 35:
                        valuation_signals.append("Trailing P/E falls in a broad middle range; compare with sector peers and expected growth.")
                    else:
                        valuation_signals.append("Trailing P/E is elevated under a broad screening threshold; strong future growth may already be priced in.")
                if isinstance(pb, (int, float)) and pd.notna(pb) and pb > 0:
                    if pb < 1:
                        valuation_signals.append("Price-to-book is below 1; investigate asset quality, profitability, and possible market concerns.")
                    elif pb <= 5:
                        valuation_signals.append("Price-to-book is in a broad middle range; its meaning depends heavily on industry and return on equity.")
                    else:
                        valuation_signals.append("Price-to-book is elevated; assess whether returns and business quality justify the premium.")
                if valuation_signals:
                    st.markdown("#### Valuation interpretation")
                    for valuation_signal in valuation_signals:
                        st.write(f"- {valuation_signal}")
                else:
                    st.info("P/E and P/B data are unavailable or unsuitable for a simple interpretation.")
                st.caption("Broad thresholds are educational screening heuristics, not sector-adjusted fair value estimates. Yahoo Finance data may be missing, delayed, or inconsistent.")
            else:
                st.info("Run Analyze Company to load valuation metrics.")

            st.subheader("Financial Snapshot")

            kpi_values = {}

            if isinstance(growth, pd.DataFrame) and not growth.empty:
                for metric in ["revenue", "net_income"]:
                    metric_rows = growth[growth["metric"].astype(str).str.lower() == metric]
                    if not metric_rows.empty:
                        metric_rows = metric_rows.sort_values("reporting_period")
                        kpi_values[metric] = metric_rows.iloc[-1]["value"]

            if isinstance(health, pd.DataFrame) and not health.empty:
                latest_health = health.sort_values("reporting_period").iloc[-1]
                for metric in ["roe_pct", "roce_pct", "debt_to_equity", "current_ratio"]:
                    if metric in latest_health.index:
                        kpi_values[metric] = latest_health[metric]

            if isinstance(cash_flow, pd.DataFrame) and not cash_flow.empty:
                latest_cash_flow = cash_flow.sort_values("reporting_period").iloc[-1]
                if "free_cash_flow" in latest_cash_flow.index:
                    kpi_values["free_cash_flow"] = latest_cash_flow["free_cash_flow"]

            kpi_labels = {
                "revenue": "Latest Revenue",
                "net_income": "Latest Net Income",
                "roe_pct": "ROE",
                "roce_pct": "ROCE",
                "debt_to_equity": "Debt / Equity",
                "current_ratio": "Current Ratio",
                "free_cash_flow": "Free Cash Flow",
            }

            kpi_items = list(kpi_values.items())

            if kpi_items:
                kpi_columns = st.columns(min(4, len(kpi_items)))

                for index, (metric, value) in enumerate(kpi_items):
                    label = kpi_labels.get(metric, metric.replace("_", " ").title())

                    if metric in ["revenue", "net_income", "free_cash_flow"]:
                        display_value = format_crore(value)
                    elif pd.isna(value):
                        display_value = "N/A"
                    elif metric.endswith("_pct"):
                        display_value = f"{float(value):.2f}%"
                    else:
                        display_value = f"{float(value):.2f}"

                    kpi_columns[index % len(kpi_columns)].metric(label, display_value)

            st.subheader("Historical Stock Prices")

            historical = data.get("historical_data")

            if isinstance(historical, pd.DataFrame) and not historical.empty:
                price_columns = [
                    column for column in ["Close", "close", "Adj Close", "adj_close"]
                    if column in historical.columns
                ]
                if price_columns:
                    render_line_chart(
                        historical[price_columns],
                        title="Historical Share Price",
                        height=340,
                        y_axis_title="Price",
                    )
                else:
                    render_line_chart(
                        historical.select_dtypes(include="number"),
                        title="Historical Company Metrics",
                        height=340,
                    )

            st.subheader("Growth Analysis")

            if isinstance(growth, pd.DataFrame) and not growth.empty:
                render_result_table(
                    growth,
                    title="Revenue and Earnings Growth",
                    subtitle="Reported financial metrics across available periods.",
                    max_height=380,
                )

                if {"metric", "reporting_period", "value"}.issubset(growth.columns):
                    trend_data = growth[
                        growth["metric"].astype(str).str.lower().isin(["revenue", "net_income"])
                    ].copy()

                    if not trend_data.empty:
                        trend_data["value_crore"] = pd.to_numeric(
                            trend_data["value"], errors="coerce"
                        ) / 10000000

                        trend_chart = trend_data.pivot_table(
                            index="reporting_period",
                            columns="metric",
                            values="value_crore",
                            aggfunc="last",
                        ).sort_index()

                        if not trend_chart.empty:
                            st.subheader("Revenue and Net Income Trends")
                            render_line_chart(
                                trend_chart,
                                title="Revenue and Net Income Trends",
                                height=340,
                                y_axis_title="₹ Crore",
                            )
                            st.caption("Values are shown in ₹ Crore.")

            st.subheader("Financial Health Analysis")

            if isinstance(health, pd.DataFrame) and not health.empty:
                render_result_table(
                    health,
                    title="Financial Health Metrics",
                    subtitle="Returns, leverage and liquidity indicators by reporting period.",
                    max_height=360,
                )

            st.subheader("Cash Flow Analysis")

            if isinstance(cash_flow, pd.DataFrame) and not cash_flow.empty:
                render_result_table(
                    cash_flow,
                    title="Cash Flow Metrics",
                    subtitle="Operating cash flow, capital expenditure and free cash flow.",
                    max_height=360,
                )

            st.subheader("Financial Interpretation")

            if isinstance(health, pd.DataFrame) and not health.empty:
                latest_health = health.sort_values("reporting_period").iloc[-1]

                interpretations = []

                roe = latest_health.get("roe_pct")
                roce = latest_health.get("roce_pct")
                debt_equity = latest_health.get("debt_to_equity")
                current_ratio = latest_health.get("current_ratio")

                if pd.notna(roe):
                    if roe >= 15:
                        interpretations.append("Strong return on equity.")
                    elif roe >= 8:
                        interpretations.append("Moderate return on equity.")
                    else:
                        interpretations.append("Low return on equity.")

                if pd.notna(roce):
                    if roce >= 15:
                        interpretations.append("Good return generated from capital employed.")
                    else:
                        interpretations.append("Capital efficiency needs further review.")

                if pd.notna(debt_equity):
                    if debt_equity < 0.5:
                        interpretations.append("Low debt relative to equity.")
                    elif debt_equity < 1:
                        interpretations.append("Moderate debt relative to equity.")
                    else:
                        interpretations.append("High debt relative to equity.")

                if pd.notna(current_ratio):
                    if current_ratio >= 1.5:
                        interpretations.append("Healthy short-term liquidity.")
                    elif current_ratio >= 1:
                        interpretations.append("Short-term liquidity appears adequate.")
                    else:
                        interpretations.append("Possible short-term liquidity pressure.")

                for interpretation in interpretations:
                    st.markdown(f'<div class="el-insight-card">{escape(str(interpretation))}</div>', unsafe_allow_html=True)

            else:
                st.info("Insufficient financial health data for interpretation.")

            if isinstance(cash_flow, pd.DataFrame) and not cash_flow.empty:
                latest_cash_flow = cash_flow.sort_values("reporting_period").iloc[-1]

                free_cash_flow = latest_cash_flow.get("free_cash_flow")
                net_income = latest_cash_flow.get("net_income")

                if pd.notna(free_cash_flow) and pd.notna(net_income):
                    if free_cash_flow > 0:
                        st.success("Latest reported free cash flow is positive.")
                    else:
                        st.warning("Latest reported free cash flow is negative.")

                    if net_income > 0 and free_cash_flow > net_income:
                        st.info("Free cash flow exceeds net income.")
                    elif net_income > 0 and free_cash_flow < net_income:
                        st.info("Free cash flow is below net income.")

            st.subheader("Financial Statements")

            statements = data.get("financial_statements", {})

            for statement_type, statement in statements.items():
                st.write(statement_type.replace("_", " ").title())

                if isinstance(statement, pd.DataFrame) and not statement.empty:
                    statement_display = statement.copy()

                    if "value" in statement_display.columns:
                        statement_display["value"] = pd.to_numeric(
                            statement_display["value"], errors="coerce"
                        ).apply(format_crore)

                    render_result_table(
                        statement_display,
                        title=statement_type.replace("_", " ").title(),
                        max_height=380,
                    )

            st.subheader("AI-Generated Company Research Insights")

            if "company_research_data" in st.session_state:
                research_data = st.session_state["company_research_data"]
                insights = generate_company_insights(research_data)

                st.markdown(f"### Overall Assessment: {insights['overall_assessment']}")

                if insights["strengths"]:
                    st.markdown("#### Strengths")
                    for item in insights["strengths"]:
                        st.markdown(f'<div class="el-insight-card"><strong>Strength</strong><br>{escape(str(item))}</div>', unsafe_allow_html=True)

                if insights["risks"]:
                    st.markdown("#### Risks")
                    for item in insights["risks"]:
                        st.markdown(f'<div class="el-insight-card"><strong>Risk to review</strong><br>{escape(str(item))}</div>', unsafe_allow_html=True)

                if insights["insights"]:
                    st.markdown("#### Financial Insights")
                    for item in insights["insights"]:
                        st.markdown(f'<div class="el-insight-card"><strong>Financial insight</strong><br>{escape(str(item))}</div>', unsafe_allow_html=True)

                if insights["investor_checks"]:
                    st.markdown("#### Points to Investigate")
                    for item in insights["investor_checks"]:
                        st.write(f"- {item}")
                    
                st.markdown(f"### Risk Level: {insights['risk_level']}")

                st.divider()
                st.subheader("Investment Research Summary")
                st.caption(
                    "A rule-based summary of reported financial indicators. It is a research aid, not a buy/sell recommendation."
                )

                summary_evidence = []
                quality_points = []
                risk_points = []
                growth_signals = []

                latest_health = None
                if isinstance(health, pd.DataFrame) and not health.empty:
                    latest_health = health.sort_values("reporting_period").iloc[-1]

                if latest_health is not None:
                    roe_value = pd.to_numeric(latest_health.get("roe_pct"), errors="coerce")
                    roce_value = pd.to_numeric(latest_health.get("roce_pct"), errors="coerce")
                    debt_value = pd.to_numeric(latest_health.get("debt_to_equity"), errors="coerce")
                    current_ratio_value = pd.to_numeric(latest_health.get("current_ratio"), errors="coerce")

                    if pd.notna(roe_value):
                        if roe_value >= 15:
                            quality_points.append(1)
                            summary_evidence.append(f"ROE is strong at {roe_value:.2f}%.")
                        elif roe_value < 8:
                            quality_points.append(-1)
                            summary_evidence.append(f"ROE is relatively low at {roe_value:.2f}%.")
                        else:
                            summary_evidence.append(f"ROE is moderate at {roe_value:.2f}%.")

                    if pd.notna(roce_value):
                        if roce_value >= 15:
                            quality_points.append(1)
                            summary_evidence.append(f"ROCE is healthy at {roce_value:.2f}%.")
                        elif roce_value < 8:
                            quality_points.append(-1)
                            summary_evidence.append(f"ROCE is low at {roce_value:.2f}%.")

                    if pd.notna(debt_value):
                        if debt_value < 0.5:
                            quality_points.append(1)
                            summary_evidence.append(f"Debt-to-equity is low at {debt_value:.2f}.")
                        elif debt_value >= 1:
                            risk_points.append(1)
                            summary_evidence.append(f"Debt-to-equity is elevated at {debt_value:.2f}.")

                    if pd.notna(current_ratio_value):
                        if current_ratio_value >= 1.5:
                            quality_points.append(1)
                            summary_evidence.append(f"Current ratio indicates reasonable liquidity at {current_ratio_value:.2f}.")
                        elif current_ratio_value < 1:
                            risk_points.append(1)
                            summary_evidence.append(f"Current ratio is below 1.0 ({current_ratio_value:.2f}), which may indicate liquidity pressure.")

                if isinstance(growth, pd.DataFrame) and not growth.empty and "yoy_growth_pct" in growth.columns:
                    for growth_metric in ["revenue", "net_income"]:
                        growth_rows = growth[growth["metric"].astype(str).str.lower() == growth_metric]
                        growth_rows = growth_rows.dropna(subset=["yoy_growth_pct"])
                        if not growth_rows.empty:
                            latest_growth = pd.to_numeric(growth_rows.sort_values("reporting_period").iloc[-1]["yoy_growth_pct"], errors="coerce")
                            if pd.notna(latest_growth):
                                growth_signals.append(latest_growth)
                                summary_evidence.append(f"Latest {growth_metric.replace('_', ' ')} year-over-year growth is {latest_growth:.2f}%.")

                if isinstance(cash_flow, pd.DataFrame) and not cash_flow.empty and "free_cash_flow" in cash_flow.columns:
                    latest_fcf = pd.to_numeric(cash_flow.sort_values("reporting_period").iloc[-1]["free_cash_flow"], errors="coerce")
                    if pd.notna(latest_fcf):
                        if latest_fcf > 0:
                            quality_points.append(1)
                            summary_evidence.append("Latest reported free cash flow is positive.")
                        else:
                            risk_points.append(1)
                            summary_evidence.append("Latest reported free cash flow is negative.")

                quality_score = sum(quality_points)
                if quality_score >= 2:
                    quality_label = "Strong indicators"
                elif quality_score <= -1:
                    quality_label = "Needs attention"
                else:
                    quality_label = "Mixed / moderate indicators"

                if growth_signals and all(value > 0 for value in growth_signals):
                    growth_label = "Positive reported growth"
                elif growth_signals and all(value < 0 for value in growth_signals):
                    growth_label = "Declining reported growth"
                elif growth_signals:
                    growth_label = "Mixed growth signals"
                else:
                    growth_label = "Growth data unavailable"

                risk_score = len(risk_points)
                if risk_score == 0 and str(insights.get("risk_level", "")).lower() in ["low", "low risk"]:
                    risk_label = "Low based on available signals"
                elif risk_score >= 2 or str(insights.get("risk_level", "")).lower() in ["high", "high risk"]:
                    risk_label = "Elevated - review risk factors"
                else:
                    risk_label = "Moderate / requires further review"

                if quality_score >= 2 and growth_label == "Positive reported growth" and risk_score == 0:
                    verdict = "Promising financial indicators; continue valuation and business research"
                elif quality_score <= -1 or risk_score >= 2 or growth_label == "Declining reported growth":
                    verdict = "Several cautionary indicators; investigate before forming an investment view"
                else:
                    verdict = "Mixed indicators; further research is needed"

                summary_col1, summary_col2, summary_col3 = st.columns(3)
                summary_col1.metric("Financial Quality", quality_label)
                summary_col2.metric("Growth Outlook", growth_label)
                summary_col3.metric("Financial Risk", risk_label)

                st.markdown(f"### Research Verdict: {verdict}")
                if summary_evidence:
                    st.markdown("#### Evidence behind the summary")
                    for evidence_item in summary_evidence:
                        st.write(f"- {evidence_item}")
                else:
                    st.info("Not enough usable financial metrics to generate a summary. Review the data coverage and statements above.")
                st.caption("This rule-based summary uses available reported metrics. It does not evaluate share valuation, future events, or your personal risk profile.")


        st.divider()
        st.subheader("Peer Company Comparison")
        st.caption("Compare two NSE companies using the same financial data pipeline.")

        peer_col1, peer_col2 = st.columns(2)

        with peer_col1:
            peer_symbol_a = st.text_input(
                "First Company Symbol",
                value="INFY",
                key="peer_symbol_a",
            ).strip().upper()

        with peer_col2:
            peer_symbol_b = st.text_input(
                "Second Company Symbol",
                value="TCS",
                key="peer_symbol_b",
            ).strip().upper()

        if st.button("Compare Companies", key="compare_companies_button"):
            if not peer_symbol_a or not peer_symbol_b:
                st.warning("Enter both NSE stock symbols.")
            elif peer_symbol_a == peer_symbol_b:
                st.warning("Enter two different company symbols to compare.")
            else:
                try:
                    with st.spinner("Fetching and comparing company financials..."):
                        peer_data_a = process_financial_data(
                            fetch_company_financial_data(
                                peer_symbol_a,
                                frequency=frequency,
                                historical_period="5y",
                            )
                        )
                        peer_data_b = process_financial_data(
                            fetch_company_financial_data(
                                peer_symbol_b,
                                frequency=frequency,
                                historical_period="5y",
                            )
                        )

                        def extract_peer_metrics(company_data):
                            metrics = {
                                "revenue_growth": None,
                                "net_income_growth": None,
                                "roe_pct": None,
                                "roce_pct": None,
                                "debt_to_equity": None,
                                "current_ratio": None,
                                "free_cash_flow": None,
                            }

                            company_growth = company_data.get("growth_analysis")
                            if isinstance(company_growth, pd.DataFrame) and not company_growth.empty:
                                for metric_name, output_name in [
                                    ("revenue", "revenue_growth"),
                                    ("net_income", "net_income_growth"),
                                ]:
                                    metric_rows = company_growth[
                                        company_growth["metric"].astype(str).str.lower() == metric_name
                                    ].copy()
                                    if not metric_rows.empty and "yoy_growth_pct" in metric_rows.columns:
                                        metric_rows = metric_rows.sort_values("reporting_period")
                                        metrics[output_name] = metric_rows.iloc[-1]["yoy_growth_pct"]

                            company_health = company_data.get("financial_health_analysis")
                            if isinstance(company_health, pd.DataFrame) and not company_health.empty:
                                latest_health_row = company_health.sort_values("reporting_period").iloc[-1]
                                for metric_name in [
                                    "roe_pct",
                                    "roce_pct",
                                    "debt_to_equity",
                                    "current_ratio",
                                ]:
                                    if metric_name in latest_health_row.index:
                                        metrics[metric_name] = latest_health_row[metric_name]

                            company_cash_flow = company_data.get("cash_flow_analysis")
                            if isinstance(company_cash_flow, pd.DataFrame) and not company_cash_flow.empty:
                                latest_cash_flow_row = company_cash_flow.sort_values("reporting_period").iloc[-1]
                                if "free_cash_flow" in latest_cash_flow_row.index:
                                    metrics["free_cash_flow"] = latest_cash_flow_row["free_cash_flow"]

                            return metrics

                        comparison = compare_companies(
                            extract_peer_metrics(peer_data_a),
                            extract_peer_metrics(peer_data_b),
                        )
                        st.session_state["peer_comparison_results"] = comparison
                        st.session_state["peer_comparison_symbols"] = (
                            peer_symbol_a,
                            peer_symbol_b,
                        )
                        comparison = comparison.rename(
                            columns={
                                "Company A": peer_symbol_a,
                                "Company B": peer_symbol_b,
                            }
                        )
                        st.session_state["peer_comparison_results"] = comparison
                        st.session_state["peer_comparison_symbols"] = (
                            peer_symbol_a,
                            peer_symbol_b,
                        )
                except Exception as error:
                    st.error(f"Company comparison failed: {error}")

        if "peer_comparison_results" in st.session_state:
            comparison_symbols = st.session_state.get("peer_comparison_symbols", ("Company A", "Company B"))
            st.subheader(
                f"{comparison_symbols[0]} vs {comparison_symbols[1]}"
            )

            comparison_display = st.session_state["peer_comparison_results"].copy()

            percentage_metrics = {
                "Revenue Growth",
                "Net Income Growth",
                "Roe Pct",
                "Roce Pct",
            }
            ratio_metrics = {
                "Debt To Equity",
                "Current Ratio",
            }

            for column in comparison_display.columns:
                if column == "Metric":
                    continue

                def format_comparison_value(metric, value):
                    if pd.isna(value):
                        return "N/A"

                    numeric_value = pd.to_numeric(value, errors="coerce")
                    if pd.isna(numeric_value):
                        return str(value)

                    if metric in percentage_metrics:
                        return f"{numeric_value:.2f}%"

                    if metric in ratio_metrics:
                        return f"{numeric_value:.2f}"

                    if metric == "Free Cash Flow":
                        return f"₹{numeric_value / 10000000:,.2f} Cr"

                    return f"{numeric_value:,.2f}"

                comparison_display[column] = comparison_display.apply(
                    lambda row: format_comparison_value(row["Metric"], row[column]),
                    axis=1,
                )

            render_result_table(
                comparison_display,
                title=f"{comparison_symbols[0]} vs {comparison_symbols[1]} · Peer Comparison",
                subtitle="Side-by-side financial and operating indicators.",
                max_height=380,
            )
            st.caption(
                "Growth, ROE and ROCE are shown as percentages. Debt-to-equity and current ratio are rounded to two decimals. "
                "Free cash flow is shown in ₹ Crore. Values use the latest available period; missing data is shown as N/A. "
                "This comparison is informational, not investment advice."
            )
    elif section == "Earnings Intelligence":
        st.header("Earnings Intelligence")
        st.caption(
            "Collect quarterly financial statements for your watchlist, "
            "compare stored collections, and review significant changes."
        )

        from intelligence.quarterly_results_collector import collect_quarterly_results
        from intelligence.earnings_intelligence_service import generate_earnings_intelligence

        watchlist = load_watchlist()

        if not watchlist:
            st.info("Add companies to your watchlist in Company Research first.")
        else:
            st.write("Watchlist:", ", ".join(watchlist))

            action_col1, action_col2 = st.columns(2)

            if action_col1.button("Collect Quarterly Results", type="primary"):
                with st.spinner("Collecting quarterly financial data..."):
                    try:
                        results = collect_quarterly_results()
                        st.session_state["quarterly_collection_results"] = results
                    except Exception as error:
                        st.error(f"Quarterly collection failed: {error}")
                        results = {}

                for symbol, result in results.items():
                    if result.get("status") == "success":
                        st.success(f"{symbol}: Quarterly data collected")
                    else:
                        st.error(f"{symbol}: {result.get('error', 'Collection failed')}")

            if action_col2.button("Analyze Earnings Intelligence"):
                with st.spinner("Comparing stored quarterly results and detecting changes..."):
                    try:
                        intelligence_results = generate_earnings_intelligence()
                        st.session_state["earnings_intelligence_results"] = intelligence_results
                    except Exception as error:
                        st.error(f"Earnings analysis failed: {error}")

            intelligence_results = st.session_state.get("earnings_intelligence_results")

            if intelligence_results:
                st.divider()
                st.subheader("Earnings Analysis Results")

                for symbol, result in intelligence_results.items():
                    with st.expander(f"{symbol} — {result.get('status', 'unknown').replace('_', ' ').title()}"):
                        status = result.get("status")

                        if status == "success":
                            comparison = result.get("comparison", {})
                            alerts = result.get("alerts", [])

                            st.markdown("#### Quarterly Financial Comparison")

                            comparison_rows = []
                            for statement_type, metrics in comparison.items():
                                for metric, values in metrics.items():
                                    if not values:
                                        continue

                                    comparison_rows.append({
                                        "Statement": statement_type.title(),
                                        "Metric": metric.replace("_", " ").title(),
                                        "Current": values.get("current"),
                                        "Previous": values.get("previous"),
                                        "Change": values.get("change"),
                                        "Growth %": values.get("growth_percent"),
                                    })

                            if comparison_rows:
                                comparison_df = pd.DataFrame(comparison_rows)
                                render_result_table(
                                    comparison_df,
                                    title=f"{symbol} · Quarterly Financial Comparison",
                                    subtitle="Current quarter compared with the previous stored period.",
                                    max_height=360,
                                )
                                if "Growth %" in comparison_df.columns and "Metric" in comparison_df.columns:
                                    quarterly_growth = pd.Series(
                                        pd.to_numeric(comparison_df["Growth %"], errors="coerce").values,
                                        index=comparison_df["Metric"].astype(str).values,
                                    ).dropna()
                                    if not quarterly_growth.empty:
                                        render_bar_chart(
                                            quarterly_growth,
                                            title=f"{symbol} · Quarterly Growth by Metric",
                                            height=300,
                                            horizontal=True,
                                            value_suffix="%",
                                        )
                            else:
                                st.info("No comparable financial metrics were found in the stored results.")

                            st.markdown("#### Financial Change Alerts")

                            if alerts:
                                alerts_df = pd.DataFrame(alerts)
                                render_result_table(
                                    alerts_df,
                                    title=f"{symbol} · Financial Change Alerts",
                                    subtitle="Threshold-based changes detected in collected quarterly results.",
                                    max_height=300,
                                )
                            else:
                                st.success("No threshold-based financial change alerts detected.")

                        elif status == "insufficient_data":
                            st.info(result.get("message", "More quarterly collections are required to compare results."))

                        elif status == "failed":
                            st.error(result.get("error", "Earnings analysis failed."))

                        else:
                            st.warning("No earnings intelligence result is available for this company.")

                st.caption(
                    "Comparisons and alerts depend on the stored provider data and collection history. "
                    "They are analytical indicators, not investment advice."
                )

    st.markdown("""
    <div class="el-disclaimer">EquityLens AI · Rule-based market and financial research. Technical and financial scores are analytical indicators, not guaranteed returns or investment advice. Market data availability depends on the data provider.</div>
    """, unsafe_allow_html=True)
    st.header("📄 Financial Report RAG")
    st.caption("Upload a financial report, index its extracted text, and ask questions grounded in its contents.")

    st.markdown("""
    <div class="el-rag-intake">
      <div class="el-rag-intake-icon">⇧</div>
      <div class="el-rag-intake-copy">
        <div class="el-rag-intake-kicker">DOCUMENT INGESTION</div>
        <div class="el-rag-intake-title">Add a financial report</div>
        <div class="el-rag-intake-subtitle">Drop a report below or browse your device. We'll extract, index and prepare it for grounded questions.</div>
      </div>
      <div class="el-rag-format-list">
        <span class="el-rag-format-pill">PDF</span>
        <span class="el-rag-format-pill">PNG</span>
        <span class="el-rag-format-pill">JPG</span>
        <span class="el-rag-format-pill">TIF</span>
      </div>
    </div>
    """, unsafe_allow_html=True)

    uploaded_report = st.file_uploader(
        "Drop your report here or browse files",
        type=["pdf", "png", "jpg", "jpeg", "tif", "tiff"],
        key="financial_report_uploader",
        label_visibility="collapsed",
    )

    if uploaded_report is not None:
        st.write(f"Selected file: {uploaded_report.name}")

        report_company = st.text_input(
            "Company name (leave blank to detect automatically)",
            key="report_company_input",
        ).strip()
        report_year = st.text_input(
            "Financial year (e.g. FY2025; leave blank to detect automatically)",
            key="report_year_input",
        ).strip()

        if st.button("📥 Process and Index Report", type="primary", key="process_financial_report"):
            with st.spinner("Validating, extracting, chunking, and indexing report..."):
                try:
                    suffix = Path(uploaded_report.name).suffix.lower()
                    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as temp_file:
                        temp_file.write(uploaded_report.getvalue())
                        temp_path = Path(temp_file.name)

                    file_validation = detect_file_type(str(temp_path))
                    if file_validation.get("status") == "rejected":
                        raise ValueError(file_validation.get("reason", "Unsupported file."))

                    if file_validation.get("file_type") == "image":
                        report_pages = load_image(str(temp_path))
                    elif file_validation.get("file_type") == "pdf":
                        report_pages = load_pdf(str(temp_path))
                    else:
                        raise ValueError("Only PDF and image reports are supported.")

                    if not report_pages:
                        raise ValueError("No readable text was extracted from the report.")

                    content_validation = validate_financial_content(report_pages)
                    if content_validation.get("status") == "rejected":
                        raise ValueError(content_validation.get("reason", "This does not appear to be a financial report."))

                    detected_company = detect_company(report_pages)
                    detected_year = detect_financial_year(report_pages)
                    company_value = report_company or detected_company
                    year_value = report_year or detected_year

                    if not company_value or not year_value:
                        st.session_state["report_metadata_pending"] = {
                            "company": company_value or "",
                            "financial_year": year_value or "",
                            "file_name": uploaded_report.name,
                            "pages": report_pages,
                            "document_type": classify_document(report_pages),
                        }
                        st.warning("Company name and financial year are required. Enter any missing values above, then process the report again.")
                    else:
                        report_chunks = chunk_pages(
                            report_pages,
                            company=company_value,
                            financial_year=year_value,
                            document_name=uploaded_report.name,
                            document_type=classify_document(report_pages),
                        )
                        report_embeddings = [
                            generate_embedding(chunk["text"]).tolist()
                            for chunk in report_chunks
                        ]
                        store_chunks(report_chunks, report_embeddings)
                        report_context = {
                            "company": company_value,
                            "financial_year": year_value,
                            "document_name": uploaded_report.name,
                        }
                        st.session_state["indexed_report_context"] = report_context
                        report_history = st.session_state.setdefault("indexed_report_history", [])
                        report_history = [item for item in report_history if item.get("document_name") != uploaded_report.name]
                        report_history.insert(0, report_context)
                        st.session_state["indexed_report_history"] = report_history[:10]
                        st.success(f"Indexed {len(report_chunks)} chunks from {uploaded_report.name}.")
                        st.rerun()
                except Exception as error:
                    st.error(f"Report processing failed: {error}")
                finally:
                    try:
                        temp_path.unlink(missing_ok=True)
                    except Exception:
                        pass

    indexed_report = st.session_state.get("indexed_report_context")
    if indexed_report:
        st.success(
            f"Report available for questions: {indexed_report['document_name']} · "
            f"{indexed_report['company']} · {indexed_report['financial_year']}"
        )
        report_question = st.text_input(
            "Ask a question about the indexed report",
            placeholder="What were the main risks or changes in revenue?",
            key="report_rag_question",
        )
        if st.button("🔎 Ask Report", key="ask_indexed_report"):
            if not report_question.strip():
                st.warning("Enter a question about the report.")
            else:
                with st.spinner("Retrieving report evidence and generating an answer..."):
                    try:
                        report_results = hybrid_search(
                            report_question.strip(),
                            top_k=50,
                            candidate_k=50,
                        )
                        target_document = str(indexed_report.get("document_name", "")).strip()
                        report_results = [
                            result
                            for result in report_results
                            if str(result.get("metadata", {}).get("document_name", "")).strip()
                            == target_document
                        ]
                        report_results = rerank_documents(
                            report_question.strip(),
                            report_results,
                            top_k=5,
                        )
                        if not report_results:
                            st.warning("No relevant evidence was found in the indexed report.")
                        else:
                            report_answer = generate_answer(report_question.strip(), report_results)
                            st.markdown('<div class="el-results-eyebrow">REPORT INTELLIGENCE · ANSWER</div>', unsafe_allow_html=True)
                            with st.container(border=True):
                                st.markdown(report_answer)
                            st.markdown("### Retrieved Evidence")
                            for evidence_index, evidence in enumerate(report_results, start=1):
                                evidence_metadata = evidence.get("metadata", {})
                                with st.expander(
                                    f"Source {evidence_index}: "
                                    f"{evidence_metadata.get('document_name', 'Report')} · "
                                    f"Page {evidence_metadata.get('page_number', 'N/A')}"
                                ):
                                    render_evidence_text(evidence.get("text", ""))
                    except Exception as error:
                        st.error(f"Report question failed: {error}")


with insight_col:
    st.markdown("""
    <div class="el-rail-heading">
      <div class="el-rail-icon">✦</div>
      <div><div class="el-rail-title">Finance Copilot</div><div class="el-rail-subtitle">Your AI financial research assistant</div></div>
    </div>
    """, unsafe_allow_html=True)

    pending_question = st.session_state.pop("copilot_pending_question", None)
    if pending_question:
        st.session_state["copilot_messages"].append({"role": "user", "content": pending_question})
        context = build_copilot_context(st.session_state)
        with st.spinner("Analyzing your financial question..."):
            try:
                answer = answer_financial_question(pending_question, context)
            except Exception as error:
                answer = f"Copilot couldn't complete the request: {error}"
        st.session_state["copilot_messages"].append({"role": "assistant", "content": answer})

    with st.container(height=260 if not st.session_state["copilot_messages"] else 350, border=True):
        if not st.session_state["copilot_messages"]:
            st.markdown("""
            <div class="el-rail-empty">
              <div class="el-rail-empty-title">Your research assistant is ready.</div>
              <div class="el-rail-empty-copy">Ask about financial metrics, company fundamentals, screener signals or loaded peer comparisons.</div>
              <div class="el-rail-empty-copy"><strong>Try:</strong> Compare INFY and TCS using the loaded peer data.</div>
            </div>
            """, unsafe_allow_html=True)
        else:
            for message in st.session_state["copilot_messages"][-8:]:
                with st.chat_message(message["role"]):
                    st.markdown(message["content"])

    with st.form("copilot_chat_form", clear_on_submit=True):
        st.text_input(
            "Ask a financial question",
            placeholder="Ask about a company or financial metric...",
            key="copilot_question",
            label_visibility="collapsed",
        )
        st.form_submit_button(
            "Send to Copilot  →",
            type="primary",
            use_container_width=True,
            on_click=submit_copilot_question,
        )

    st.markdown("""
    <div class="el-rail-section-title">RECENT REPORTS</div>
    """, unsafe_allow_html=True)
    report_history = st.session_state.get("indexed_report_history", [])
    current_report = st.session_state.get("indexed_report_context")
    if current_report and not any(item.get("document_name") == current_report.get("document_name") for item in report_history):
        report_history = [current_report] + report_history
    if report_history:
        for report in report_history[:4]:
            with st.container(border=True):
                st.markdown(f"**▤ {report.get('document_name', 'Financial report')}**")
                st.caption(f"{report.get('company', 'Company not set')} · {report.get('financial_year', 'Year not set')}")
                st.markdown('<span class="el-indexed-pill">INDEXED · READY</span>', unsafe_allow_html=True)
    else:
        with st.container(border=True):
            st.markdown("**No indexed reports yet**")
            st.caption("Upload an annual report in Financial Report RAG to make it available here.")

    st.markdown("""
    <div class="el-rail-section-title">MARKET PULSE</div>
    """, unsafe_allow_html=True)
    if isinstance(snapshot, pd.DataFrame) and not snapshot.empty and "change_pct" in snapshot.columns and "symbol" in snapshot.columns:
        pulse = snapshot[["symbol", "change_pct"]].copy()
        pulse["change_pct"] = pd.to_numeric(pulse["change_pct"], errors="coerce")
        pulse = pulse.dropna(subset=["change_pct"]).sort_values("change_pct", ascending=False).head(4)
        if not pulse.empty:
            for _, stock in pulse.iterrows():
                change = float(stock["change_pct"])
                change_color = "#39d99a" if change >= 0 else "#ff7185"
                st.markdown(f"<div class='el-pulse-row'><span>{stock['symbol']}</span><strong style='color:{change_color};'>{change:+.2f}%</strong></div>", unsafe_allow_html=True)
        else:
            st.caption("No price-movement data available in the current scan.")
    else:
        st.caption("Run Scan Market to populate this panel with current scan results.")

    st.markdown("""
    <div class="el-rail-footnote">Market data is provided by external sources and may be delayed or unavailable. Research indicators are informational, not investment advice.</div>
    """, unsafe_allow_html=True)
