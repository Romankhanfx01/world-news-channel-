"""
🌍  World News Live — Streamlit App
=====================================
Premium UI/UX | LangGraph + Google News RSS
FREE — no API keys required.

Usage:
    streamlit run news_streamlit.py
"""

import os
import sys
import json
import re
import html
import time
from datetime import datetime, timezone
from typing import Annotated, Sequence, TypedDict
from urllib.parse import quote
import operator

import streamlit as st

# ── Page config (MUST be first) ────────────────────────────────────────
st.set_page_config(
    page_title="World News Live",
    page_icon="🌐",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS (Design System from UI/UX Pro Max) ──────────────────────
st.markdown("""
<style>
/* ═══════════════════════════════════════════
   Design System: World News Live
   Style: Data-Dense Dashboard + Flat Design
   Colors: Primary #3B82F6 | CTA #F97316
   Fonts:  Fira Code / Fira Sans
   ═══════════════════════════════════════════ */

@import url('https://fonts.googleapis.com/css2?family=Fira+Code:wght@400;500;600;700&family=Fira+Sans:wght@300;400;500;600;700&display=swap');

/* ── Root Variables ─────────────────────── */
:root {
    --primary: #3B82F6;
    --primary-light: #60A5FA;
    --primary-dark: #2563EB;
    --accent: #F97316;
    --accent-light: #FB923C;
    --bg: #F8FAFC;
    --bg-card: #FFFFFF;
    --bg-sidebar: #0F172A;
    --text: #1E293B;
    --text-secondary: #64748B;
    --text-muted: #94A3B8;
    --border: #E2E8F0;
    --radius: 12px;
    --radius-sm: 8px;
    --shadow: 0 1px 3px rgba(0,0,0,0.06), 0 1px 2px rgba(0,0,0,0.04);
    --shadow-hover: 0 10px 25px rgba(0,0,0,0.08), 0 4px 10px rgba(0,0,0,0.04);
    --transition: 200ms ease;
}

/* ── Global ─────────────────────────────── */
.stApp {
    background-color: var(--bg);
    font-family: 'Fira Sans', -apple-system, BlinkMacSystemFont, sans-serif;
}

h1, h2, h3, h4, h5, h6 {
    font-family: 'Fira Code', monospace;
    color: var(--text);
    letter-spacing: -0.02em;
}

p, li, div, span {
    font-family: 'Fira Sans', -apple-system, BlinkMacSystemFont, sans-serif;
    color: var(--text);
    line-height: 1.6;
}

/* ── Hide Streamlit Branding ──────────── */
#MainMenu {visibility: hidden;}
header {visibility: hidden;}
footer {visibility: hidden;}
.stAppToolbar {display: none;}

/* ── Sidebar ────────────────────────────── */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0F172A 0%, #1E293B 100%) !important;
    border-right: none;
}
section[data-testid="stSidebar"] .stMarkdown,
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] span,
section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3,
section[data-testid="stSidebar"] label {
    color: #E2E8F0 !important;
}
section[data-testid="stSidebar"] .stButton button {
    background: rgba(255,255,255,0.08);
    color: #E2E8F0;
    border: 1px solid rgba(255,255,255,0.1);
    border-radius: var(--radius-sm);
    font-family: 'Fira Sans', sans-serif;
    font-size: 0.85rem;
    transition: all var(--transition);
    cursor: pointer;
    min-height: 44px;
}
section[data-testid="stSidebar"] .stButton button:hover {
    background: rgba(59,130,246,0.2);
    border-color: var(--primary-light);
    transform: translateX(2px);
}
section[data-testid="stSidebar"] .stButton button:focus-visible {
    outline: 2px solid var(--primary-light);
    outline-offset: 2px;
}
section[data-testid="stSidebar"] .sidebar-title {
    font-family: 'Fira Code', monospace;
    font-size: 1.25rem;
    font-weight: 700;
    color: #F8FAFC;
    padding-bottom: 0.5rem;
    border-bottom: 1px solid rgba(255,255,255,0.1);
    margin-bottom: 1rem;
}
section[data-testid="stSidebar"] .sidebar-label {
    font-size: 0.7rem;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: var(--text-muted);
    font-weight: 600;
}

/* ── Main Content ───────────────────────── */
.stMain .block-container {
    padding-top: 1.5rem !important;
    max-width: 1280px;
}

/* ── Title ──────────────────────────────── */
.app-title {
    font-family: 'Fira Code', monospace;
    font-size: 1.75rem;
    font-weight: 700;
    color: var(--text);
    display: flex;
    align-items: center;
    gap: 0.75rem;
    margin-bottom: 0.25rem;
}
.app-title .accent-dot {
    display: inline-block;
    width: 10px;
    height: 10px;
    background: var(--accent);
    border-radius: 50%;
    animation: pulse-dot 2s ease-in-out infinite;
}
@keyframes pulse-dot {
    0%, 100% { opacity: 1; transform: scale(1); }
    50% { opacity: 0.6; transform: scale(0.85); }
}
.app-subtitle {
    font-size: 0.95rem;
    color: var(--text-secondary);
    margin-bottom: 1.5rem;
}

/* ── Search Box ─────────────────────────── */
.stTextInput > div > div {
    border-radius: var(--radius) !important;
    border: 1.5px solid var(--border) !important;
    background: var(--bg-card) !important;
    transition: all var(--transition) !important;
    box-shadow: var(--shadow) !important;
    min-height: 48px;
}
.stTextInput > div > div:focus-within {
    border-color: var(--primary) !important;
    box-shadow: 0 0 0 3px rgba(59,130,246,0.15) !important;
}
.stTextInput input {
    font-family: 'Fira Sans', sans-serif !important;
    font-size: 1rem !important;
    color: var(--text) !important;
    padding: 0.75rem 1rem !important;
}
.stTextInput input::placeholder {
    color: var(--text-muted) !important;
    font-weight: 400;
}

/* ── Search & Filter Buttons ──────────── */
.stButton > button {
    border-radius: var(--radius-sm) !important;
    font-family: 'Fira Sans', sans-serif !important;
    font-weight: 600 !important;
    font-size: 0.9rem !important;
    transition: all var(--transition) !important;
    cursor: pointer !important;
    min-height: 44px !important;
    min-width: 44px !important;
}
.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, var(--primary) 0%, var(--primary-dark) 100%) !important;
    color: white !important;
    border: none !important;
    box-shadow: 0 4px 14px rgba(59,130,246,0.3) !important;
}
.stButton > button[kind="primary"]:hover {
    transform: translateY(-1px) !important;
    box-shadow: 0 6px 20px rgba(59,130,246,0.4) !important;
}
.stButton > button[kind="primary"]:active {
    transform: translateY(0px) !important;
}
.stButton > button[kind="primary"]:focus-visible {
    outline: 2px solid var(--primary-dark) !important;
    outline-offset: 2px !important;
}

/* ── Selectbox ──────────────────────────── */
.stSelectbox > div > div {
    border-radius: var(--radius-sm) !important;
    border: 1.5px solid var(--border) !important;
    min-height: 44px !important;
}
.stSelectbox > div > div:focus-within {
    border-color: var(--primary) !important;
    box-shadow: 0 0 0 3px rgba(59,130,246,0.15) !important;
}

/* ── Metric Cards ───────────────────────── */
.stMetric {
    background: var(--bg-card);
    border-radius: var(--radius);
    padding: 1rem 1.25rem;
    border: 1px solid var(--border);
    box-shadow: var(--shadow);
    transition: all var(--transition);
}
.stMetric:hover {
    box-shadow: var(--shadow-hover);
    transform: translateY(-2px);
}
.stMetric label {
    font-family: 'Fira Code', monospace !important;
    font-size: 0.75rem !important;
    text-transform: uppercase !important;
    letter-spacing: 0.06em !important;
    color: var(--text-secondary) !important;
}
.stMetric [data-testid="stMetricValue"] {
    font-family: 'Fira Code', monospace !important;
    font-size: 1.75rem !important;
    font-weight: 700 !important;
    color: var(--text) !important;
}

/* ── Article Cards ──────────────────────── */
.article-card {
    background: var(--bg-card);
    border-radius: var(--radius);
    padding: 1.25rem 1.5rem;
    margin-bottom: 1rem;
    border: 1px solid var(--border);
    box-shadow: var(--shadow);
    transition: all var(--transition);
    cursor: pointer;
}
.article-card:hover {
    box-shadow: var(--shadow-hover);
    border-color: var(--primary-light);
    transform: translateY(-2px);
}
.article-card:focus-within {
    outline: 2px solid var(--primary);
    outline-offset: 2px;
    border-radius: var(--radius);
}
.article-number {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 28px;
    height: 28px;
    background: var(--primary);
    color: white;
    font-family: 'Fira Code', monospace;
    font-size: 0.75rem;
    font-weight: 600;
    border-radius: 6px;
    margin-right: 0.75rem;
    flex-shrink: 0;
}
.article-title {
    font-family: 'Fira Code', monospace;
    font-size: 1rem;
    font-weight: 600;
    color: var(--text);
    margin-bottom: 0.4rem;
    display: flex;
    align-items: flex-start;
    gap: 0.5rem;
}
.article-snippet {
    font-size: 0.875rem;
    color: var(--text-secondary);
    line-height: 1.6;
    margin: 0.4rem 0;
}
.article-meta {
    font-size: 0.78rem;
    color: var(--text-muted);
    display: flex;
    flex-wrap: wrap;
    gap: 0.5rem;
    align-items: center;
    margin-top: 0.5rem;
}
.article-meta .badge {
    display: inline-flex;
    align-items: center;
    gap: 0.25rem;
    padding: 2px 10px;
    border-radius: 20px;
    font-size: 0.72rem;
    font-weight: 500;
}
.article-meta .badge-source {
    background: #EFF6FF;
    color: var(--primary-dark);
}
.article-meta .badge-date {
    background: #FFF7ED;
    color: #9A3412;
}
.article-link {
    color: var(--primary);
    text-decoration: none;
    font-weight: 500;
    transition: color var(--transition);
    font-size: 0.8rem;
}
.article-link:hover {
    color: var(--primary-dark);
    text-decoration: underline;
}

/* ── Skeleton Loader ────────────────────── */
@keyframes shimmer {
    0% { background-position: -200% 0; }
    100% { background-position: 200% 0; }
}
.skeleton {
    background: linear-gradient(90deg, #F1F5F9 25%, #E2E8F0 50%, #F1F5F9 75%);
    background-size: 200% 100%;
    animation: shimmer 1.5s ease-in-out infinite;
    border-radius: var(--radius-sm);
    margin-bottom: 1rem;
}
.skeleton-title { height: 22px; width: 70%; }
.skeleton-text { height: 14px; width: 100%; margin-top: 8px; }
.skeleton-text-short { height: 14px; width: 45%; margin-top: 6px; }

/* ── Divider ────────────────────────────── */
.stDivider {
    border-color: var(--border) !important;
    margin: 1.5rem 0 !important;
}

/* ── Status Messages ────────────────────── */
.stAlert {
    border-radius: var(--radius) !important;
    border-left: 4px solid var(--primary) !important;
    background: #EFF6FF !important;
}
.stAlert p {
    color: var(--text) !important;
}

/* ── Expander ───────────────────────────── */
.streamlit-expanderHeader {
    font-family: 'Fira Sans', sans-serif !important;
    font-weight: 600 !important;
    background: var(--bg-card) !important;
    border-radius: var(--radius-sm) !important;
    border: 1px solid var(--border) !important;
    transition: all var(--transition) !important;
    min-height: 44px !important;
}
.streamlit-expanderHeader:hover {
    border-color: var(--primary-light) !important;
}
.streamlit-expanderContent {
    border: 1px solid var(--border);
    border-top: none;
    border-radius: 0 0 var(--radius-sm) var(--radius-sm);
    background: var(--bg-card);
    padding: 1rem !important;
}

/* ── Caption / Footer ──────────────────── */
.stCaption {
    color: var(--text-muted) !important;
    font-size: 0.75rem !important;
}

/* ── Responsive: mobile ────────────────── */
@media (max-width: 768px) {
    .article-title { font-size: 0.9rem; }
    .article-snippet { font-size: 0.8rem; }
    .stMetric [data-testid="stMetricValue"] { font-size: 1.25rem !important; }
    .app-title { font-size: 1.25rem; }
}
</style>
""", unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════════════
# SVG Icons (no emojis — design system rule)
# ═══════════════════════════════════════════════════════════════════════

SVG_GLOBE = """
<svg xmlns="http://www.w3.org/2000/svg" width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="#3B82F6" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
  <circle cx="12" cy="12" r="10"/><line x1="2" y1="12" x2="22" y2="12"/>
  <path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/>
</svg>"""

SVG_SEARCH = """
<svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
  <circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/>
</svg>"""

SVG_NEWSPAPER = """
<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
  <path d="M4 22h16a2 2 0 0 0 2-2V4a2 2 0 0 0-2-2H8a2 2 0 0 0-2 2v16a2 2 0 0 1-4 0v-9"/>
</svg>"""

SVG_CLOCK = """
<svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
  <circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/>
</svg>"""

SVG_EXTERNAL = """
<svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
  <path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"/><polyline points="15 3 21 3 21 9"/><line x1="10" y1="14" x2="21" y2="3"/>
</svg>"""

SVG_TAG = """
<svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
  <path d="M20.59 13.41l-7.17 7.17a2 2 0 0 1-2.83 0L2 12V2h10l8.59 8.59a2 2 0 0 1 0 2.82z"/><line x1="7" y1="7" x2="7.01" y2="7"/>
</svg>"""

SVG_BOOK_OPEN = """
<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
  <path d="M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2z"/><path d="M22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 1 3-3h7z"/>
</svg>"""

SVG_TRASH = """
<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
  <polyline points="3 6 5 6 21 6"/><path d="M19 6l-1 14a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2L5 6"/><path d="M10 11v6"/><path d="M14 11v6"/><path d="M9 6V4a1 1 0 0 1 1-1h4a1 1 0 0 1 1 1v2"/>
</svg>"""

SVG_INFO = """
<svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#3B82F6" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
  <circle cx="12" cy="12" r="10"/><line x1="12" y1="16" x2="12" y2="12"/><line x1="12" y1="8" x2="12.01" y2="8"/>
</svg>"""

# ═══════════════════════════════════════════════════════════════════════
# Imports
# ═══════════════════════════════════════════════════════════════════════

from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage
from langchain_core.tools import tool
from langgraph.graph import StateGraph, END, START
from langgraph.prebuilt import ToolNode
from langgraph.checkpoint.memory import MemorySaver

try:
    import feedparser
except ImportError:
    st.error("feedparser not installed. Run: pip install feedparser")
    st.stop()

try:
    from duckduckgo_search import DDGS
    HAVE_DDG = True
except ImportError:
    HAVE_DDG = False


# ═══════════════════════════════════════════════════════════════════════
#  STATE SCHEMA
# ═══════════════════════════════════════════════════════════════════════

class NewsState(TypedDict):
    messages:     Annotated[Sequence[BaseMessage], operator.add]
    country:      str
    news_results: list
    summary:      str


# ═══════════════════════════════════════════════════════════════════════
#  NEWS FETCHERS (cached 10 min)
# ═══════════════════════════════════════════════════════════════════════

@st.cache_data(ttl=600, show_spinner=False)
def fetch_news_google(country: str, max_results: int = 12) -> list[dict]:
    query = quote(f"{country} news")
    url = (f"https://news.google.com/rss/search?q={query}"
           f"&hl=en-US&gl=US&ceid=US:en")
    feed = feedparser.parse(url)
    articles = []
    for entry in feed.entries[:max_results]:
        articles.append({
            "title":   html.unescape(entry.get("title", "")),
            "body":    html.unescape(entry.get("description", "") or entry.get("summary", "")),
            "date":    _fmt_date(entry.get("published", "")),
            "source":  _extract_source(entry.get("source", {}).get("title", "")
                                       if hasattr(entry, "source") else ""),
            "url":     entry.get("link", ""),
        })
    return articles


@st.cache_data(ttl=600, show_spinner=False)
def fetch_news_ddg(country: str, max_results: int = 10) -> list[dict]:
    if not HAVE_DDG:
        return []
    try:
        with DDGS() as ddgs:
            results = list(ddgs.news(keywords=f"{country} news", max_results=max_results))
        return [{"title": r.get("title", ""), "body": r.get("body", ""),
                 "date": r.get("date", ""), "source": r.get("source", ""),
                 "url": r.get("url", "")} for r in results]
    except Exception:
        return []


def _fmt_date(raw: str) -> str:
    if not raw:
        return ""
    try:
        dt = datetime.strptime(raw.rsplit(" ", 1)[0], "%a, %d %b %Y %H:%M:%S")
        return dt.strftime("%b %d, %Y")
    except (ValueError, IndexError):
        return raw[:20]


def _extract_source(raw: str) -> str:
    if not raw:
        return ""
    return re.sub(r"\s*\(.*?\)\s*$", "", raw).strip()


# ═══════════════════════════════════════════════════════════════════════
#  LANGCHAIN TOOLS
# ═══════════════════════════════════════════════════════════════════════

@tool
def search_news(query: str, max_results: int = 12) -> str:
    """Search for current news articles about a topic or country."""
    articles = fetch_news_google(query, max_results=max_results)
    if not articles:
        articles = fetch_news_ddg(query, max_results=max_results)
    if not articles:
        return json.dumps({"status": "no_results", "results": []})
    return json.dumps({"status": "ok", "results": articles}, indent=2)


@tool
def search_web(query: str, max_results: int = 5) -> str:
    """General web search for supplementary info."""
    if not HAVE_DDG:
        return json.dumps({"status": "unavailable", "message": "DuckDuckGo not installed"})
    try:
        with DDGS() as ddgs:
            results = list(ddgs.text(keywords=query, max_results=max_results))
        simplified = [{"title": r.get("title", ""), "body": r.get("body", ""),
                       "href": r.get("href", "")} for r in results]
        return json.dumps({"status": "ok", "results": simplified}, indent=2)
    except Exception as e:
        return json.dumps({"status": "error", "message": str(e)})


tools = [search_news, search_web]
tools_by_name = {t.name: t for t in tools}


# ═══════════════════════════════════════════════════════════════════════
#  LLM
# ═══════════════════════════════════════════════════════════════════════

_llm = None
api_key = os.environ.get("OPENAI_API_KEY", "")
if api_key:
    try:
        from langchain_openai import ChatOpenAI
        _llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.3, api_key=api_key)
    except Exception:
        _llm = None

if _llm is None:
    try:
        import urllib.request
        urllib.request.urlopen("http://localhost:11434/api/tags", timeout=2)
        from langchain_ollama import ChatOllama
        _llm = ChatOllama(model="llama3.2", temperature=0.3)
    except Exception:
        _llm = None

USE_FALLBACK = _llm is None
model = _llm.bind_tools(tools) if _llm else None


# ═══════════════════════════════════════════════════════════════════════
#  LANGGRAPH NODES
# ═══════════════════════════════════════════════════════════════════════

SYSTEM_PROMPT = """You are a helpful news assistant with access to two tools:

1.  search_news  — searches for LATEST NEWS articles (use this for current events).
2.  search_web   — general web search (use for facts / context about a country).

When the user mentions a country:
  - First call search_news for "latest news <country>"
  - If the user asks about a specific topic (e.g. "technology news in Japan"),
    search for that combination.
  - Summarise the news in a clear, structured format with source + date.

Be friendly, concise, and always cite sources."""


def agent_node(state: NewsState):
    messages = state["messages"]
    if model and not USE_FALLBACK:
        full_messages = [SystemMessage(content=SYSTEM_PROMPT)] + list(messages)
        response = model.invoke(full_messages)
        return {"messages": [response]}

    last_msg = messages[-1] if messages else None
    if isinstance(last_msg, HumanMessage):
        country = last_msg.content.strip()
        for prefix in ["news about ", "news from ", "in ", "for ", "about "]:
            if country.lower().startswith(prefix):
                country = country[len(prefix):]
                break
        ai_msg = AIMessage(
            content="",
            tool_calls=[{
                "name": "search_news",
                "args": {"query": f"latest news {country}", "max_results": 12},
                "id": "call_news_1",
            }]
        )
        return {"messages": [ai_msg], "country": country}
    return {"messages": [AIMessage(content="Sorry, I didn't understand that.")]}


def tool_executor_node(state: NewsState):
    messages = state["messages"]
    last_msg = messages[-1] if messages else None
    results = []
    if hasattr(last_msg, 'tool_calls') and last_msg.tool_calls:
        for tc in last_msg.tool_calls:
            tool_name = tc.get("name", "")
            tool_args = tc.get("args", {})
            if tool_name in tools_by_name:
                try:
                    result = tools_by_name[tool_name].invoke(tool_args)
                except Exception as e:
                    result = json.dumps({"status": "error", "message": str(e)})
                results.append({"tool": tool_name, "result": result})
    return {"messages": [AIMessage(content="(tool results collected)")],
            "news_results": results}


def summarizer_node(state: NewsState):
    news_results = state.get("news_results", [])
    country = state.get("country", "")
    if not country:
        country = "the specified country"

    articles = []
    for nr in news_results:
        try:
            data = json.loads(nr["result"])
            if data.get("status") == "ok":
                articles.extend(data.get("results", []))
        except (json.JSONDecodeError, TypeError, KeyError):
            continue

    summary = json.dumps({
        "country": country,
        "count": len(articles),
        "shown": min(10, len(articles)),
        "articles": [{
            "number": i+1,
            "title": a.get("title", "").strip(),
            "snippet": re.sub(r"<[^>]+>", "", a.get("body", "")[:300] + "…" if len(a.get("body", "")) > 300 else a.get("body", "")),
            "meta": " | ".join(filter(None, [
                f"**Source:** {a.get('source','')}".strip() if a.get('source','') else "",
                f"**Date:** {a.get('date','')}".strip() if a.get('date','') else "",
            ])),
            "url": a.get("url", ""),
            "source": a.get("source", ""),
            "date": a.get("date", ""),
        } for i, a in enumerate(articles[:10])],
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }, indent=2)

    return {"messages": [AIMessage(content=summary)], "summary": summary}


# ═══════════════════════════════════════════════════════════════════════
#  BUILD GRAPH
# ═══════════════════════════════════════════════════════════════════════

workflow = StateGraph(NewsState)
workflow.add_node("agent",      agent_node)
workflow.add_node("tools",      tool_executor_node)
workflow.add_node("summarizer", summarizer_node)
workflow.add_edge(START, "agent")

def should_continue(state: NewsState) -> str:
    messages = state["messages"]
    if not messages:
        return END
    last = messages[-1]
    if hasattr(last, 'tool_calls') and last.tool_calls:
        return "tools"
    return END

workflow.add_conditional_edges("agent", should_continue, ["tools", END])
workflow.add_edge("tools", "summarizer")
workflow.add_edge("summarizer", END)

memory = MemorySaver()
app = workflow.compile(checkpointer=memory)


# ═══════════════════════════════════════════════════════════════════════
#  AGENT RUNNER
# ═══════════════════════════════════════════════════════════════════════

def run_agent(country: str) -> dict:
    config = {"configurable": {"thread_id": f"st-{int(time.time())}"}}
    inputs = {"messages": [HumanMessage(content=country)]}
    final = {"articles": [], "country": country, "raw_summary": ""}
    for event in app.stream(inputs, config):
        for node_name, output in event.items():
            for msg in output.get("messages", []):
                if isinstance(msg, AIMessage) and msg.content:
                    if node_name == "summarizer":
                        final["raw_summary"] = msg.content
                        try:
                            data = json.loads(msg.content)
                            if "articles" in data:
                                final["articles"] = data["articles"]
                                final["country"] = data.get("country", country)
                                final["count"] = data.get("count", 0)
                        except json.JSONDecodeError:
                            pass
    return final


# ═══════════════════════════════════════════════════════════════════════
#  STREAMLIT UI
# ═══════════════════════════════════════════════════════════════════════

# ── Sidebar ────────────────────────────────────────────────────────────

with st.sidebar:
    st.markdown(
        f'<div class="sidebar-title">'
        f'{SVG_GLOBE} World News Live'
        f'</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="sidebar-label">About</div>'
        '<p style="font-size:0.85rem;color:#94A3B8;line-height:1.6;">'
        "Search live news from any country. Powered by LangGraph + Google News RSS. "
        "No API keys required.</p>",
        unsafe_allow_html=True,
    )

    st.markdown('<div class="sidebar-label" style="margin-top:1.5rem;">Quick Search</div>',
                unsafe_allow_html=True)

    quick_searches = [
        ("United States", "US"),
        ("Japan", "JP"),
        ("Germany", "DE"),
        ("Brazil", "BR"),
        ("India", "IN"),
        ("United Kingdom", "UK"),
        ("France", "FR"),
        ("Australia", "AU"),
    ]

    for label, key in quick_searches:
        if st.button(f"  {label}", key=f"q_{key}", use_container_width=True):
            st.session_state["query"] = label

    st.markdown('<div class="sidebar-label" style="margin-top:1.5rem;">Actions</div>',
                unsafe_allow_html=True)

    if st.button(f"  Clear Results", key="clear_btn", use_container_width=True):
        st.session_state.pop("results", None)
        st.session_state.pop("query", None)
        st.rerun()

    st.markdown('<div class="sidebar-label" style="margin-top:2rem;">System</div>',
                unsafe_allow_html=True)
    st.markdown(
        f'<p style="font-size:0.75rem;color:#64748B;">'
        f'LLM: {"Active" if _llm else "Rule-based"}<br>'
        f'Cache: 10 min TTL<br>'
        f'Source: Google News RSS</p>',
        unsafe_allow_html=True,
    )

# ── Main Content ───────────────────────────────────────────────────────

# Title
st.markdown(
    f'<div class="app-title">'
    f'{SVG_GLOBE} World News Live'
    f'<span class="accent-dot"></span>'
    f'</div>',
    unsafe_allow_html=True,
)
st.markdown(
    '<p class="app-subtitle">'
    "Search the latest headlines from any country — updated in real time."
    "</p>",
    unsafe_allow_html=True,
)

# Search row
search_col, filter_col = st.columns([3, 1], gap="small")

with search_col:
    query = st.text_input(
        "Search",
        value=st.session_state.get("query", ""),
        placeholder='e.g. "Japan", "technology in Germany", "Brazil politics"...',
        label_visibility="collapsed",
    )
    st.session_state["query"] = query

with filter_col:
    topic_filter = st.selectbox(
        "Topic",
        ["All", "Technology", "Business", "Sports", "Politics", "Science", "Health", "Entertainment"],
        label_visibility="collapsed",
    )

btn_col1, btn_col2 = st.columns([1, 5])
with btn_col1:
    search_clicked = st.button(
        f" Search",
        type="primary",
        use_container_width=True,
    )

# ── Run Search ─────────────────────────────────────────────────────────

if (search_clicked or query != st.session_state.get("last_query", "")) and query.strip():
    st.session_state["last_query"] = query.strip()

    with st.spinner("Fetching latest headlines..."):
        result = run_agent(query.strip())

    if result["articles"]:
        st.session_state["results"] = result
    else:
        st.session_state["results"] = {
            "articles": [],
            "country": query.strip(),
            "count": 0,
        }

# ── Display Results ────────────────────────────────────────────────────

results = st.session_state.get("results")

if results is not None:
    articles = results.get("articles", [])
    country = results.get("country", "")
    count = results.get("count", len(articles))

    if not articles:
        st.warning(f"No news found for **{country}**. Try a different country or topic.")
    else:
        # Stats row
        mc1, mc2, mc3, _ = st.columns([1.5, 1.5, 1.5, 5.5])
        mc1.metric("Country", country.split(",")[0] if "," in country else country)
        mc2.metric("Articles Found", count)
        mc3.metric("Showing", min(10, len(articles)))

        st.divider()

        # Filter by topic
        filtered = articles
        if topic_filter != "All":
            tf = topic_filter.lower()
            filtered = [a for a in articles if tf in a.get("title", "").lower()
                        or tf in a.get("snippet", "").lower()]
        if not filtered:
            filtered = articles

        # Article cards
        for art in filtered:
            title = art.get("title", "Untitled")
            snippet = art.get("snippet", "")
            url = art.get("url", "")
            source = art.get("source", "")
            date = art.get("date", "")
            num = art.get("number", 1)

            meta_parts = []
            if source:
                meta_parts.append(f'<span class="badge badge-source">{SVG_TAG} {source}</span>')
            if date:
                meta_parts.append(f'<span class="badge badge-date">{SVG_CLOCK} {date}</span>')

            card_html = f"""
            <div class="article-card" tabindex="0" role="article">
                <div class="article-title">
                    <span class="article-number">{num}</span>
                    <span>{title}</span>
                </div>
                <div class="article-snippet">{snippet}</div>
                <div class="article-meta">
                    {''.join(meta_parts)}
                    {'<a href="' + url + '" target="_blank" rel="noopener noreferrer" class="article-link">' + SVG_EXTERNAL + ' Open article →</a>' if url else ''}
                </div>
            </div>
            """

            st.markdown(card_html, unsafe_allow_html=True)

        # Footer
        st.caption(
            f"Last updated: {datetime.now(timezone.utc).strftime('%B %d, %Y at %H:%M UTC')} "
            f"| Data: Google News RSS"
        )

else:
    # Empty state — hero area
    st.markdown('<div style="text-align:center;padding:3rem 1rem;">'
                f'<div style="font-size:3rem;color:#3B82F6;opacity:0.3;margin-bottom:1rem;">{SVG_NEWSPAPER}</div>'
                '<h3 style="color:#64748B;font-weight:400;">Enter a country to start exploring</h3>'
                '<p style="color:#94A3B8;font-size:0.9rem;">'
                'Try typing "Japan", "Brazil", or "technology in Germany" above.</p>'
                '</div>',
                unsafe_allow_html=True,
    )

    with st.expander("About this App"):
        st.markdown("""
        | Component | Technology |
        |---|---|
        | **Agent Framework** | LangGraph (StateGraph) |
        | **News Source** | Google News RSS (free) |
        | **Fallback Search** | DuckDuckGo |
        | **LLM (optional)** | OpenAI / Ollama / Groq |
        | **UI** | Streamlit + Custom CSS |

        **Design System:** Data-Dense Dashboard + Flat Design  
        **Typography:** Fira Code (headings) / Fira Sans (body)  
        **Color Palette:** Primary `#3B82F6` · Accent `#F97316` · BG `#F8FAFC`
        """)
