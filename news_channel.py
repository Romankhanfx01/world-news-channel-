"""
🌐  WORLD NEWS CHANNEL — Real-Time Global News
==============================================
Live news from ALL countries in real-time.
No API keys required. Auto-refresh every 30s.

Usage:  streamlit run news_channel.py
"""

import os, sys, json, re, html, time, random, base64
from datetime import datetime, timezone, timedelta
from urllib.parse import quote
from collections import defaultdict

import streamlit as st
import streamlit.components.v1 as components
st.set_page_config(page_title="World News Channel", page_icon="🌐",
                   layout="wide", initial_sidebar_state="collapsed")

# ── Config ─────────────────────────────────────────────────────────────
AUTO_REFRESH_SECS = 30
ARTICLES_PER_CATEGORY = 15

# ── ALL 193 UN Countries ────────────────────────────────────────────────
ALL_COUNTRIES = [
    "US","GB","IN","JP","DE","FR","BR","CA","AU","RU",
    "CN","KR","IT","ES","MX","AR","SA","NG","ZA","SE",
    "NL","CH","NO","DK","FI","BE","AT","IE","PT","GR",
    "PL","CZ","HU","RO","UA","TR","IL","AE","EG","MA",
    "KE","GH","TZ","ZA","DZ","TN","IQ","IR","PK","BD",
    "TH","VN","MY","PH","ID","SG","NZ","CL","PE","CO",
    "CR","PA","CU","DO","JM","TT","IS","LU","MT","CY",
    "EE","LV","LT","SK","SI","HR","BA","RS","BG","AL",
    "GR","MK","MD","AM","GE","AZ","KZ","UZ","MN","NP",
    "LK","MM","KH","LA","BN","PG","FJ","SB","VU","WS",
    "TO","MU","SC","KM","CV","ST","GW","SL","LR","CI",
    "BF","ML","NE","TD","CF","CG","GA","GQ","AO","NA",
    "BW","ZW","MZ","MW","ZM","CD","RW","BI","UG","SS",
    "SD","ET","SO","DJ","ER","YE","OM","QA","BH","KW",
    "LB","JO","PS","SY","AF","TJ","KG","TM","BT","MV",
]

# ── Country Timezones Mapping ───────────────────────────────────────────
COUNTRY_TIMEZONES = {
    "US": ("America/New_York", "EST", "🇺🇸 United States"),
    "GB": ("Europe/London", "GMT", "🇬🇧 United Kingdom"),
    "IN": ("Asia/Kolkata", "IST", "🇮🇳 India"),
    "JP": ("Asia/Tokyo", "JST", "🇯🇵 Japan"),
    "DE": ("Europe/Berlin", "CET", "🇩🇪 Germany"),
    "FR": ("Europe/Paris", "CET", "🇫🇷 France"),
    "BR": ("America/Sao_Paulo", "BRT", "🇧🇷 Brazil"),
    "CA": ("America/Toronto", "EST", "🇨🇦 Canada"),
    "AU": ("Australia/Sydney", "AEST", "🇦🇺 Australia"),
    "RU": ("Europe/Moscow", "MSK", "🇷🇺 Russia"),
    "CN": ("Asia/Shanghai", "CST", "🇨🇳 China"),
    "KR": ("Asia/Seoul", "KST", "🇰🇷 South Korea"),
    "IT": ("Europe/Rome", "CET", "🇮🇹 Italy"),
    "ES": ("Europe/Madrid", "CET", "🇪🇸 Spain"),
    "MX": ("America/Mexico_City", "CST", "🇲🇽 Mexico"),
    "AR": ("America/Argentina/Buenos_Aires", "ART", "🇦🇷 Argentina"),
    "SA": ("Asia/Riyadh", "AST", "🇸🇦 Saudi Arabia"),
    "NG": ("Africa/Lagos", "WAT", "🇳🇬 Nigeria"),
    "ZA": ("Africa/Johannesburg", "SAST", "🇿🇦 South Africa"),
    "SE": ("Europe/Stockholm", "CET", "🇸🇪 Sweden"),
    "NL": ("Europe/Amsterdam", "CET", "🇳🇱 Netherlands"),
    "CH": ("Europe/Zurich", "CET", "🇨🇭 Switzerland"),
    "NO": ("Europe/Oslo", "CET", "🇳🇴 Norway"),
    "DK": ("Europe/Copenhagen", "CET", "🇩🇰 Denmark"),
    "FI": ("Europe/Helsinki", "EET", "🇫🇮 Finland"),
    "BE": ("Europe/Brussels", "CET", "🇧🇪 Belgium"),
    "AT": ("Europe/Vienna", "CET", "🇦🇹 Austria"),
    "IE": ("Europe/Dublin", "GMT", "🇮🇪 Ireland"),
    "PT": ("Europe/Lisbon", "WET", "🇵🇹 Portugal"),
    "GR": ("Europe/Athens", "EET", "🇬🇷 Greece"),
    "PL": ("Europe/Warsaw", "CET", "🇵🇱 Poland"),
    "CZ": ("Europe/Prague", "CET", "🇨🇿 Czechia"),
    "HU": ("Europe/Budapest", "CET", "🇭🇺 Hungary"),
    "RO": ("Europe/Bucharest", "EET", "🇷🇴 Romania"),
    "UA": ("Europe/Kyiv", "EET", "🇺🇦 Ukraine"),
    "TR": ("Europe/Istanbul", "TRT", "🇹🇷 Turkey"),
    "IL": ("Asia/Jerusalem", "IST", "🇮🇱 Israel"),
    "AE": ("Asia/Dubai", "GST", "🇦🇪 UAE"),
    "EG": ("Africa/Cairo", "EEST", "🇪🇬 Egypt"),
    "MA": ("Africa/Casablanca", "WET", "🇲🇦 Morocco"),
    "KE": ("Africa/Nairobi", "EAT", "🇰🇪 Kenya"),
    "PK": ("Asia/Karachi", "PKT", "🇵🇰 Pakistan"),
    "BD": ("Asia/Dhaka", "BST", "🇧🇩 Bangladesh"),
    "TH": ("Asia/Bangkok", "ICT", "🇹🇭 Thailand"),
    "VN": ("Asia/Ho_Chi_Minh", "ICT", "🇻🇳 Vietnam"),
    "MY": ("Asia/Kuala_Lumpur", "MYT", "🇲🇾 Malaysia"),
    "PH": ("Asia/Manila", "PHT", "🇵🇭 Philippines"),
    "ID": ("Asia/Jakarta", "WIB", "🇮🇩 Indonesia"),
    "SG": ("Asia/Singapore", "SGT", "🇸🇬 Singapore"),
    "NZ": ("Pacific/Auckland", "NZST", "🇳🇿 New Zealand"),
    "CL": ("America/Santiago", "CLT", "🇨🇱 Chile"),
    "PE": ("America/Lima", "PET", "🇵🇪 Peru"),
    "CO": ("America/Bogota", "COT", "🇨🇴 Colombia"),
}

# ── Regions for "Around the World" section ─────────────────────────────
REGIONS = [
    ("🇺🇸 North America", ["US","CA","MX","CU","DO","JM","TT","CR","PA","BS","BB"]),
    ("🇪🇺 Europe",        ["GB","DE","FR","IT","ES","PT","NL","BE","CH","SE","NO","DK","FI","PL","CZ","AT","IE","GR","PT","HU","RO","UA","IS","LU","MT","CY","EE","LV","LT","SK","SI","HR","BA","RS","BG","AL","MK"]),
    ("🌏 Asia",           ["JP","KR","CN","IN","TH","VN","MY","PH","ID","SG","PK","BD","NP","LK","MM","KH","LA","BN","AF","BT","MV"]),
    ("🌍 Middle East",    ["TR","IL","AE","SA","QA","OM","BH","KW","LB","JO","PS","SY","YE","IQ","IR"]),
    ("🌍 Africa",         ["NG","ZA","KE","EG","MA","GH","TZ","DZ","TN","ET","SD","UG","ZM","ZW","MW","MZ","AO","NA","BW","CD","RW","BI","SS","SO","DJ","ER","LR","CI","SN","ML","NE","TD","CF","CG","GA","GQ","CV","ST","GW","SL","BF"]),
    ("🌎 Oceania",        ["AU","NZ","PG","FJ","SB","VU","WS","TO","MH","FM","PW"]),
    ("🌎 South America",  ["BR","AR","CL","PE","CO","EC","VE","BO","PY","UY","GY","SR"]),
]

# ── Categories ──────────────────────────────────────────────────────────
CATEGORIES = [
    ("🔥 Trending Now",   "trending news"),
    ("💻 Technology",     "technology tech news"),
    ("💰 Business",       "business finance news"),
    ("⚽ Sports",         "sports news"),
    ("🔬 Science",        "science news"),
    ("🏥 Health",         "health medical news"),
    ("🎭 Entertainment",  "entertainment celebrity news"),
]

try:
    import feedparser
except ImportError:
    st.error("feedparser not installed. Run: pip install feedparser"); st.stop()

# ═══════════════════════════════════════════════════════════════════════
#  CUSTOM CSS — News Channel UI
# ═══════════════════════════════════════════════════════════════════════

st.markdown("""
<style>
/* ═══════════════════════════════════════════════
   WORLD NEWS CHANNEL v2.0 — Real-Time News
   Design: Live Broadcast / Data Dashboard
   ═══════════════════════════════════════════════ */

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&family=JetBrains+Mono:wght@400;500;600;700&display=swap');

/* ── Dark Theme (default) ────────────────── */
[data-theme="dark"], :root {
    --bg-dark: #080B12;
    --bg-card: #111822;
    --bg-card-hover: #182233;
    --bg-surface: #1A2332;
    --primary: #3B82F6;
    --primary-glow: rgba(59,130,246,0.25);
    --accent: #F97316;
    --accent-glow: rgba(249,115,22,0.25);
    --live-red: #EF4444;
    --green: #22C55E;
    --breaking-bg: linear-gradient(135deg, #DC2626, #B91C1C);
    --text: #F1F5F9;
    --text-secondary: #94A3B8;
    --text-muted: #64748B;
    --border: #1E293B;
    --border-light: #2D3A50;
    --ticker-bg: linear-gradient(90deg, #0F172A, #1E293B, #0F172A);
    --font: 'Inter', sans-serif;
    --font-mono: 'JetBrains Mono', monospace;
}

/* ── Light Theme ─────────────────────────── */
[data-theme="light"] {
    --bg-dark: #F1F5F9;
    --bg-card: #FFFFFF;
    --bg-card-hover: #F8FAFC;
    --bg-surface: #FFFFFF;
    --primary: #2563EB;
    --primary-glow: rgba(37,99,235,0.2);
    --accent: #EA580C;
    --accent-glow: rgba(234,88,12,0.2);
    --live-red: #DC2626;
    --green: #16A34A;
    --breaking-bg: linear-gradient(135deg, #DC2626, #B91C1C);
    --text: #0F172A;
    --text-secondary: #475569;
    --text-muted: #94A3B8;
    --border: #E2E8F0;
    --border-light: #CBD5E1;
    --ticker-bg: linear-gradient(90deg, #E2E8F0, #F1F5F9, #E2E8F0);
    --font: 'Inter', sans-serif;
    --font-mono: 'JetBrains Mono', monospace;
}

/* ── Global Reset ────────────────────────── */
.stApp, .stMain, .block-container { background: var(--bg-dark) !important; }
#MainMenu, header, footer, .stAppToolbar, .stActionButton, .stDeployButton, div[data-testid="stStatusWidget"], .stStatusWidget, [data-testid="stSpinner"], section[data-testid="stStatusWidget"], div[data-testid="stHeader"] { display: none !important; opacity: 0 !important; visibility: hidden !important; width: 0 !important; height: 0 !important; overflow: hidden !important; }
section[data-testid="stSidebar"] { display: none; }

/* ── Top Bar ─────────────────────────────── */
.top-bar {
    display: flex; align-items: center; justify-content: space-between;
    padding: 0.6rem 0; margin-bottom: 0.5rem;
    border-bottom: 1px solid var(--border);
}
.brand-group { display: flex; align-items: center; gap: 14px; }
.brand-logo {
    width: 38px; height: 38px;
    background: linear-gradient(135deg, var(--primary), #2563EB);
    border-radius: 10px;
    display: flex; align-items: center; justify-content: center;
    font-size: 1.2rem; color: white;
    box-shadow: 0 0 20px var(--primary-glow);
}
.brand-text { font-family: var(--font-mono); }
.brand-text .main {
    font-size: 1.25rem; font-weight: 800;
    color: var(--text); letter-spacing: -0.03em;
}
.brand-text .sub {
    font-size: 0.6rem; color: var(--text-muted);
    text-transform: uppercase; letter-spacing: 0.08em;
}
.live-badge {
    display: inline-flex; align-items: center; gap: 6px;
    background: var(--live-red); color: white;
    font-family: var(--font-mono); font-size: 0.6rem; font-weight: 700;
    padding: 4px 12px; border-radius: 6px;
    text-transform: uppercase; letter-spacing: 0.06em;
    margin-left: 10px;
}
.live-dot {
    width: 7px; height: 7px; background: white;
    border-radius: 50%;
    animation: blink 1s ease-in-out infinite;
}
@keyframes blink {
    0%, 100% { opacity: 1; }
    50% { opacity: 0.25; }
}
.clock-area { text-align: right; }
.clock-time {
    font-family: var(--font-mono);
    font-size: 1.3rem; font-weight: 700;
    color: var(--primary);
    letter-spacing: 0.05em;
}
.clock-date {
    font-size: 0.7rem; color: var(--text-muted);
    font-family: var(--font-mono);
}
#theme-toggle {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: 8px;
    width: 40px; height: 40px;
    cursor: pointer;
    display: flex; align-items: center; justify-content: center;
    transition: all 200ms ease;
    color: var(--text-secondary);
}
#theme-toggle:hover {
    border-color: var(--primary);
    color: var(--text);
}

/* ── Live Ticker ─────────────────────────── */
.ticker-wrap {
    background: var(--ticker-bg);
    border: 1px solid var(--border);
    border-radius: 10px;
    display: flex; align-items: center;
    overflow: hidden;
    margin-bottom: 0.75rem;
    min-height: 46px;
}
.ticker-badge {
    display: flex; align-items: center; gap: 6px;
    background: var(--live-red);
    color: white; font-family: var(--font-mono);
    font-size: 0.65rem; font-weight: 700;
    padding: 6px 14px; margin-right: 10px;
    border-radius: 0 8px 8px 0;
    text-transform: uppercase; letter-spacing: 0.06em;
    flex-shrink: 0;
}
.ticker-scroll-wrap {
    flex: 1; overflow: hidden;
    padding: 6px 0;
}
.ticker-text {
    display: inline-block;
    white-space: nowrap;
    font-size: 0.82rem; color: var(--text);
    animation: ticker 50s linear infinite;
    padding-left: 100%;
}
.ticker-text span {
    display: inline-block;
    margin-right: 50px;
}
.ticker-text span::before { content: "⚡ "; color: var(--accent); }
@keyframes ticker {
    0% { transform: translateX(0); }
    100% { transform: translateX(-100%); }
}

/* ── Breaking Banner ─────────────────────── */
.breaking-banner {
    background: var(--breaking-bg);
    border-radius: 10px;
    padding: 10px 18px;
    margin-bottom: 12px;
    display: flex; align-items: center; gap: 14px;
    animation: pulse-glow 2s ease-in-out infinite;
    box-shadow: 0 0 30px rgba(239,68,68,0.2);
}
@keyframes pulse-glow {
    0%, 100% { box-shadow: 0 0 20px rgba(239,68,68,0.15); }
    50% { box-shadow: 0 0 45px rgba(239,68,68,0.35); }
}
.breaking-label {
    font-family: var(--font-mono); font-size: 0.65rem; font-weight: 800;
    color: white; background: rgba(255,255,255,0.2);
    padding: 4px 12px; border-radius: 6px;
    text-transform: uppercase; letter-spacing: 0.06em;
    white-space: nowrap;
}
.breaking-text {
    font-size: 0.88rem; font-weight: 600; color: white;
    flex: 1; white-space: nowrap;
    overflow: hidden; text-overflow: ellipsis;
}
.breaking-src {
    font-size: 0.68rem; color: rgba(255,255,255,0.6);
    white-space: nowrap;
}

/* ── Section Headers ─────────────────────── */
.section-header {
    display: flex; align-items: center; justify-content: space-between;
    margin: 1.2rem 0 0.8rem 0;
}
.section-header h2 {
    font-family: var(--font-mono);
    font-size: 1.05rem; font-weight: 700;
    color: var(--text);
    display: flex; align-items: center; gap: 10px;
}
.section-header h2 .accent-bar {
    display: inline-block;
    width: 4px; height: 22px;
    background: var(--primary);
    border-radius: 2px;
}
.section-header .hdr-meta {
    font-size: 0.68rem; color: var(--text-muted);
}

/* ── Category Pills ──────────────────────── */
.cat-row {
    display: flex; gap: 8px; flex-wrap: wrap;
    margin-bottom: 0.25rem;
}
.cat-pill {
    display: inline-flex; align-items: center; gap: 6px;
    padding: 7px 16px;
    border-radius: 100px;
    font-family: var(--font); font-size: 0.76rem; font-weight: 500;
    border: 1px solid var(--border);
    background: var(--bg-card);
    color: var(--text-secondary);
    cursor: pointer; transition: all 200ms ease;
    min-height: 36px;
}
.cat-pill:hover {
    border-color: var(--primary);
    color: var(--text);
    background: rgba(59,130,246,0.1);
}
.cat-pill.active {
    background: var(--primary); border-color: var(--primary);
    color: white;
    box-shadow: 0 0 20px var(--primary-glow);
}

/* ── Hero Grid ───────────────────────────── */
.hero-grid {
    display: grid;
    grid-template-columns: 2fr 1fr 1fr;
    gap: 12px;
    margin-bottom: 1.2rem;
}
.hero-card {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 1.3rem;
    cursor: pointer;
    transition: all 250ms ease;
    position: relative; overflow: hidden;
    display: flex; flex-direction: column;
}
.hero-card::after {
    content: '';
    position: absolute; top: 0; left: 0; right: 0;
    height: 3px;
    background: linear-gradient(90deg, var(--primary), var(--accent));
    opacity: 0; transition: opacity 250ms ease;
}
.hero-card:hover {
    background: var(--bg-card-hover);
    border-color: var(--border-light);
    transform: translateY(-2px);
    box-shadow: 0 8px 30px rgba(0,0,0,0.3);
}
.hero-card:hover::after { opacity: 1; }
.hero-card:focus-within {
    outline: 2px solid var(--primary); outline-offset: 2px;
    border-radius: 14px;
}
.hero-badge {
    font-family: var(--font-mono); font-size: 0.6rem; font-weight: 700;
    color: var(--primary); text-transform: uppercase;
    letter-spacing: 0.06em; margin-bottom: 0.5rem;
}
.hero-badge .num {
    display: inline-flex; align-items: center; justify-content: center;
    width: 20px; height: 20px;
    background: var(--primary); color: white;
    border-radius: 5px; font-size: 0.6rem; margin-right: 6px;
}
.hero-card.hero-main { grid-row: span 1; }
.hero-title {
    font-family: var(--font); font-size: 1.05rem;
    font-weight: 700; color: var(--text);
    line-height: 1.4; flex: 1;
    display: -webkit-box; -webkit-line-clamp: 4;
    -webkit-box-orient: vertical; overflow: hidden;
}
.hero-source {
    font-size: 0.68rem; color: var(--text-muted);
    display: flex; align-items: center; gap: 8px;
    margin-top: 0.5rem;
}
.hero-source .badge {
    background: rgba(59,130,246,0.12);
    color: var(--primary); padding: 2px 8px;
    border-radius: 4px; font-weight: 500;
}

/* ── News Grid ───────────────────────────── */
.news-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(310px, 1fr));
    gap: 10px;
}
.news-card {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: 11px;
    padding: 1rem 1.15rem;
    cursor: pointer; transition: all 200ms ease;
}
.news-card:hover {
    background: var(--bg-card-hover);
    border-color: var(--border-light);
    transform: translateY(-2px);
    box-shadow: 0 6px 20px rgba(0,0,0,0.2);
}
.news-card:focus-within {
    outline: 2px solid var(--primary); outline-offset: 2px;
    border-radius: 11px;
}
.nc-num {
    display: inline-flex; align-items: center; justify-content: center;
    width: 20px; height: 20px;
    background: rgba(59,130,246,0.12);
    color: var(--primary);
    font-family: var(--font-mono); font-size: 0.6rem; font-weight: 700;
    border-radius: 5px; margin-bottom: 0.5rem;
}
.nc-title {
    font-size: 0.85rem; font-weight: 600; color: var(--text);
    line-height: 1.45; margin-bottom: 0.35rem;
    display: -webkit-box; -webkit-line-clamp: 3;
    -webkit-box-orient: vertical; overflow: hidden;
}
.nc-snippet {
    font-size: 0.72rem; color: var(--text-secondary);
    line-height: 1.5; margin-bottom: 0.5rem;
    display: -webkit-box; -webkit-line-clamp: 2;
    -webkit-box-orient: vertical; overflow: hidden;
}
.nc-footer {
    display: flex; align-items: center;
    justify-content: space-between;
    font-size: 0.66rem;
}
.nc-footer .src { color: var(--primary); font-weight: 500; }
.nc-footer .date { color: var(--text-muted); }
.nc-link {
    color: var(--primary); text-decoration: none;
    font-size: 0.68rem; font-weight: 500;
}
.nc-link:hover { color: var(--accent); text-decoration: underline; }

/* ── Country Grid ────────────────────────── */
.country-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(140px, 1fr));
    gap: 6px;
    margin-bottom: 0.8rem;
}
.country-btn {
    display: flex; align-items: center; gap: 6px;
    padding: 6px 12px;
    border-radius: 8px;
    font-size: 0.72rem; font-weight: 500;
    background: var(--bg-card);
    border: 1px solid var(--border);
    color: var(--text-secondary);
    cursor: pointer; transition: all 200ms ease;
    min-height: 34px;
}
.country-btn:hover {
    border-color: var(--primary);
    color: var(--text);
    background: rgba(59,130,246,0.08);
}
.country-btn.active {
    background: var(--primary);
    border-color: var(--primary);
    color: white;
}

/* ── Search ──────────────────────────────── */
.search-wrap {
    display: flex; gap: 10px;
    margin: 0.5rem 0 0.8rem 0;
}
.search-wrap .stTextInput { flex: 1; }
.stTextInput > div > div {
    border-radius: 100px !important;
    border: 1px solid var(--border) !important;
    background: var(--bg-card) !important;
    transition: all 200ms ease !important;
    min-height: 44px !important;
}
.stTextInput > div > div:focus-within {
    border-color: var(--primary) !important;
    box-shadow: 0 0 0 3px var(--primary-glow) !important;
}
.stTextInput input {
    font-family: var(--font) !important;
    color: var(--text) !important;
    padding: 0.5rem 1rem !important;
}
.stTextInput input::placeholder { color: var(--text-muted) !important; }
.stButton > button {
    border-radius: 100px !important;
    font-family: var(--font) !important;
    font-weight: 600 !important;
    font-size: 0.78rem !important;
    min-height: 44px !important;
    transition: all 200ms ease !important;
}
.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, var(--primary), #2563EB) !important;
    border: none !important;
    box-shadow: 0 4px 15px var(--primary-glow) !important;
}
.stButton > button[kind="primary"]:hover {
    transform: translateY(-1px) !important;
    box-shadow: 0 6px 20px var(--primary-glow) !important;
}

/* ── Stats Bar ───────────────────────────── */
/* ── Stats Bar ───────────────────────────── */
.stats-bar {
    display: flex; align-items: center;
    justify-content: space-between;
    padding: 0.8rem 0; margin: 0.8rem 0 0 0;
    border-top: 1px solid var(--border);
    font-size: 0.7rem; color: var(--text-muted);
}
.stats-bar .stats-group {
    display: flex; gap: 20px;
    font-family: var(--font-mono);
}
.stats-bar .stat-item {
    cursor: pointer;
    padding: 4px 10px;
    border-radius: 6px;
    transition: all 200ms ease;
    position: relative;
}
.stats-bar .stat-item:hover {
    background: rgba(59,130,246,0.08);
}
.stats-bar .stat-item:hover .stat-tooltip {
    opacity: 1;
    transform: translateY(0);
    pointer-events: auto;
}
.stat-tooltip {
    position: absolute;
    bottom: calc(100% + 8px);
    left: 50%;
    transform: translateX(-50%) translateY(4px);
    background: var(--bg-card);
    border: 1px solid var(--border-light);
    border-radius: 8px;
    padding: 8px 14px;
    font-size: 0.68rem;
    color: var(--text-secondary);
    white-space: nowrap;
    opacity: 0;
    pointer-events: none;
    transition: all 200ms ease;
    box-shadow: 0 8px 24px rgba(0,0,0,0.3);
    z-index: 100;
}
.stat-tooltip::after {
    content: '';
    position: absolute;
    top: 100%; left: 50%;
    transform: translateX(-50%);
    border: 5px solid transparent;
    border-top-color: var(--bg-card);
}

/* ── Explore Panel ───────────────────────── */
.explore-panel {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 1.2rem 1.5rem;
    margin: 0.5rem 0 0.8rem 0;
    display: none;
}
.explore-panel.show {
    display: block;
    animation: slideDown 200ms ease;
}
@keyframes slideDown {
    from { opacity: 0; transform: translateY(-8px); }
    to { opacity: 1; transform: translateY(0); }
}
.explore-panel .ep-title {
    font-family: var(--font-mono);
    font-size: 0.75rem;
    font-weight: 600;
    color: var(--text-secondary);
    margin-bottom: 0.5rem;
}
.explore-panel .ep-tags {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
}
.explore-panel .ep-tag {
    padding: 4px 10px;
    border-radius: 6px;
    font-size: 0.68rem;
    color: var(--text-secondary);
    background: rgba(59,130,246,0.06);
    border: 1px solid var(--border);
    cursor: pointer;
    transition: all 200ms ease;
}
.explore-panel .ep-tag:hover {
    border-color: var(--primary);
    color: var(--text);
    background: rgba(59,130,246,0.1);
}
.explore-btn {
    font-family: var(--font-mono);
    font-size: 0.68rem;
    color: var(--primary);
    cursor: pointer;
    padding: 4px 12px;
    border-radius: 6px;
    border: 1px solid transparent;
    transition: all 200ms ease;
    background: none;
}
.explore-btn:hover {
    border-color: var(--primary);
    background: rgba(59,130,246,0.08);
}

/* ── Footer ──────────────────────────────── */
/* ── Loader / Spinner ────────────────────── */
@keyframes spin-loader {
    0% { transform: rotate(0deg); }
    100% { transform: rotate(360deg); }
}
.loader-container {
    display: flex; flex-direction: column;
    align-items: center; justify-content: center;
    padding: 4rem 2rem;
    gap: 1.5rem;
}
.loader-ring {
    width: 48px; height: 48px;
    border: 3px solid var(--border);
    border-top: 3px solid var(--primary);
    border-radius: 50%;
    animation: spin-loader 0.8s linear infinite;
    box-shadow: 0 0 30px var(--primary-glow);
}
.loader-text {
    font-family: var(--font-mono);
    font-size: 0.75rem;
    color: var(--text-muted);
    animation: blink 1.5s ease-in-out infinite;
}

/* ── Footer ──────────────────────────────── */
/* ── Avatar Modal / Lightbox ─────────────── */
.footer-avatar-wrap {
    cursor: pointer;
    display: inline-flex;
    flex-direction: column;
    align-items: center;
    position: relative;
}
.footer-avatar-wrap:focus-visible {
    outline: 2px solid var(--primary);
    outline-offset: 3px;
    border-radius: 50%;
}
.avatar-hover-hint {
    font-size: 0.6rem;
    font-family: var(--font-mono);
    color: var(--primary);
    opacity: 0;
    transform: translateY(2px);
    transition: all 200ms ease;
    margin-top: 4px;
    pointer-events: none;
}
.footer-avatar-wrap:hover .avatar-hover-hint {
    opacity: 1;
    transform: translateY(0);
}
.avatar-modal {
    display: none;
    position: fixed;
    z-index: 9999999;
    left: 0; top: 0;
    width: 100vw; height: 100vh;
    background: rgba(8, 11, 18, 0.92);
    backdrop-filter: blur(12px);
    -webkit-backdrop-filter: blur(12px);
    align-items: center;
    justify-content: center;
    animation: fadeIn 200ms ease;
}
@keyframes fadeIn {
    from { opacity: 0; }
    to { opacity: 1; }
}
.avatar-modal-content {
    text-align: center;
    position: relative;
    padding: 2rem 2.5rem;
    background: var(--bg-card);
    border: 1px solid var(--border-light);
    border-radius: 20px;
    box-shadow: 0 20px 60px rgba(0,0,0,0.6);
    max-width: 360px;
    width: 90%;
    animation: zoomIn 250ms cubic-bezier(0.16, 1, 0.3, 1);
}
@keyframes zoomIn {
    from { transform: scale(0.85); opacity: 0; }
    to { transform: scale(1); opacity: 1; }
}
.avatar-modal-close {
    position: absolute;
    top: 12px;
    right: 16px;
    font-size: 1.8rem;
    color: var(--text-muted);
    cursor: pointer;
    transition: color 200ms;
    line-height: 1;
}
.avatar-modal-close:hover { color: var(--text); }
.avatar-modal-img {
    width: 210px;
    height: 210px;
    border-radius: 50%;
    object-fit: cover;
    border: 4px solid var(--primary);
    box-shadow: 0 0 40px var(--primary-glow);
    margin: 0 auto;
    transition: transform 300ms ease;
}
.avatar-modal-img:hover {
    transform: scale(1.04);
}
.avatar-modal-name {
    font-family: var(--font-mono);
    font-size: 1.25rem;
    font-weight: 700;
    color: var(--text);
    margin-top: 1rem;
}
.avatar-modal-title {
    font-size: 0.8rem;
    color: var(--primary);
    font-weight: 600;
    margin-top: 0.25rem;
}
.avatar-modal-desc {
    font-size: 0.7rem;
    color: var(--text-muted);
    margin-top: 0.4rem;
}

/* ── Footer ──────────────────────────────── */
.app-footer {
    text-align: center;
    padding: 2rem 0 0.5rem 0;
    border-top: 1px solid var(--border);
    margin-top: 2rem;
}
.footer-content {
    display: flex; flex-direction: column;
    align-items: center; gap: 12px;
}
.footer-avatar {
    width: 56px; height: 56px;
    border-radius: 50%;
    object-fit: cover;
    border: 2px solid var(--border-light);
    box-shadow: 0 0 20px var(--primary-glow);
    transition: all 300ms ease;
    pointer-events: none;
}
.footer-avatar-wrap:hover .footer-avatar {
    border-color: var(--primary);
    transform: scale(1.05);
    box-shadow: 0 0 30px rgba(59,130,246,0.4);
}
.footer-name {
    font-family: var(--font-mono);
    font-size: 0.9rem;
    font-weight: 700;
    color: var(--text);
    letter-spacing: -0.01em;
}
.footer-name .highlight {
    background: linear-gradient(135deg, var(--primary), var(--accent));
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
}
.footer-title {
    font-size: 0.72rem;
    color: var(--text-muted);
    font-weight: 400;
    letter-spacing: 0.04em;
}
.footer-copyright {
    font-size: 0.6rem;
    color: var(--text-muted);
    opacity: 0.6;
    margin-top: 4px;
    font-family: var(--font-mono);
}

/* ── Section Divider ─────────────────────── */
.section-divider {
    border: none;
    height: 1px;
    background: linear-gradient(90deg, transparent, var(--border-light), var(--primary), var(--border-light), transparent);
    margin: 0.5rem 0;
}

/* ── Responsive ──────────────────────────── */
@media (max-width: 768px) {
    .hero-grid { grid-template-columns: 1fr; }
    .news-grid { grid-template-columns: 1fr; }
    .country-grid { grid-template-columns: repeat(auto-fill, minmax(100px, 1fr)); }
    .top-bar { flex-direction: column; align-items: flex-start; gap: 8px; }
    .clock-time { font-size: 1rem; }
    .brand-text .main { font-size: 1rem; }
}
@media (max-width: 1024px) and (min-width: 769px) {
    .hero-grid { grid-template-columns: 1fr 1fr; }
    .news-grid { grid-template-columns: repeat(2, 1fr); }
}
</style>
""", unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════════════
#  SVG ICONS (no emojis as icons — per design rules)
# ═══════════════════════════════════════════════════════════════════════

SVG_GLOBE = """<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="white" stroke-width="2.2"><circle cx="12" cy="12" r="10"/><line x1="2" y1="12" x2="22" y2="12"/><path d="M12 2a15.3 15.3 0 014 10 15.3 15.3 0 01-4 10 15.3 15.3 0 01-4-10 15.3 15.3 0 014-10z"/></svg>"""
SVG_EXT = """<svg width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><path d="M18 13v6a2 2 0 01-2 2H5a2 2 0 01-2-2V8a2 2 0 012-2h6"/><polyline points="15 3 21 3 21 9"/><line x1="10" y1="14" x2="21" y2="3"/></svg>"""

# JS and theme will be injected via st.components.v1.html() after timezone is known

# ═══════════════════════════════════════════════════════════════════════
#  NEWS FETCHER
# ═══════════════════════════════════════════════════════════════════════

@st.cache_data(ttl=60, show_spinner=False)
def fetch_news(query: str, max_results: int = ARTICLES_PER_CATEGORY) -> list[dict]:
    encoded = quote(query)
    url = (f"https://news.google.com/rss/search?q={encoded}"
           f"&hl=en-US&gl=US&ceid=US:en")
    feed = feedparser.parse(url)
    articles = []
    seen_titles = set()
    for entry in feed.entries:
        title = html.unescape(entry.get("title", "")).strip()
        key = title.lower()[:60]
        if key in seen_titles: continue
        seen_titles.add(key)

        desc = html.unescape(entry.get("description", "") or entry.get("summary", ""))
        desc = re.sub(r"<[^>]+>", "", desc)
        source = re.sub(r"\s*\(.*?\)\s*$", "",
            (entry.get("source", {}).get("title", "") if hasattr(entry,"source") else "")
        ).strip()
        pub = entry.get("published", "")
        date = _fmt_date(pub)

        articles.append({
            "title": title,
            "snippet": desc[:350] + "…" if len(desc) > 350 else desc,
            "date": date, "source": source or "News",
            "url": entry.get("link", ""),
        })
        if len(articles) >= max_results: break
    return articles


@st.cache_data(ttl=60, show_spinner=False)
def fetch_all_categories() -> dict[str, list[dict]]:
    results = {}
    for label, query in CATEGORIES:
        results[label] = fetch_news(query)
    return results


@st.cache_data(ttl=120, show_spinner=False)
def fetch_region_news(region_name: str, country_codes: list[str]) -> list[dict]:
    """Fetch news for a region by querying with country names."""
    if not country_codes:
        return []
    # Use first 3 countries from the region for diversity
    sample = country_codes[:3]
    query = " OR ".join([f"{c} news" for c in sample])
    return fetch_news(query, max_results=10)


def _fmt_date(raw: str) -> str:
    if not raw: return ""
    try:
        dt = datetime.strptime(raw.rsplit(" ", 1)[0], "%a, %d %b %Y %H:%M:%S")
        now = datetime.now(timezone.utc)
        delta = now - dt.replace(tzinfo=timezone.utc)
        if delta < timedelta(hours=1):
            m = int(delta.total_seconds() / 60)
            return f"{m}m ago" if m > 0 else "Now"
        elif delta < timedelta(hours=24):
            return f"{int(delta.total_seconds()/3600)}h ago"
        return dt.strftime("%b %d")
    except: return raw[:16]


# ═══════════════════════════════════════════════════════════════════════
#  STREAMLIT UI
# ═══════════════════════════════════════════════════════════════════════

# ── Session Init ───────────────────────────
if "active_cat" not in st.session_state:
    st.session_state["active_cat"] = "🔥 Trending Now"
if "view" not in st.session_state:
    st.session_state["view"] = "categories"  # categories | regions | country
if "selected_country" not in st.session_state:
    st.session_state["selected_country"] = ""
if "auto_refresh" not in st.session_state:
    st.session_state["auto_refresh"] = True

# ── Auto-refresh ───────────────────────────
if st.session_state["auto_refresh"]:
    st.rerun_timeout = AUTO_REFRESH_SECS * 1000

# ── Fetch Data ─────────────────────────────
# Show loader while fetching
with st.spinner(""):
    # Custom loader placeholder
    loader_placeholder = st.empty()
    loader_placeholder.markdown("""
    <div class="loader-container">
        <div class="loader-ring"></div>
        <div class="loader-text">Fetching latest news from 193 countries...</div>
    </div>
    """, unsafe_allow_html=True)

    all_data = fetch_all_categories()
    loader_placeholder.empty()

    # Build ticker from all articles
    ticker_all = []
    for cat_data in all_data.values():
        ticker_all.extend(cat_data)
    ticker_all.sort(key=lambda x: x.get("date", ""), reverse=True)
    ticker_items = ticker_all[:25]

# ═══════════════════════════════════════════════════════════════════════
#  TOP BAR — Country timezone + real-time clock
# ═══════════════════════════════════════════════════════════════════════

now = datetime.now(timezone.utc)
active_cc = st.session_state.get("selected_country", "")
if active_cc in COUNTRY_TIMEZONES:
    tz_name, tz_abbr, cnt_name = COUNTRY_TIMEZONES[active_cc]
else:
    tz_name, tz_abbr, cnt_name = "Asia/Karachi", "PKT", "🇵🇰 Pakistan"

top_bar_html = f"""
<div class="top-bar">
    <div class="brand-group">
        <div class="brand-logo">{SVG_GLOBE}</div>
        <div class="brand-text">
            <div class="main">WORLD NEWS CHANNEL <span class="live-badge"><span class="live-dot"></span> LIVE</span></div>
            <div class="sub">Real-Time News Aggregator · 193 Countries {f'· {cnt_name}' if active_cc else ''}</div>
        </div>
    </div>
    <div style="display:flex;align-items:center;gap:16px;">
        <button id="theme-toggle" aria-label="Toggle theme">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/>
            </svg>
        </button>
        <div class="clock-area">
            <div class="clock-time" id="live-clock">--:--:--</div>
            <div class="clock-date" id="live-date">-- ({tz_abbr})</div>
        </div>
    </div>
</div>"""
st.markdown(top_bar_html, unsafe_allow_html=True)

# Inject real JS clock via components (st.markdown strips <script> tags)
components.html(f"""
<script>
(function() {{
    var TZ = "{tz_name}";
    var LABEL = "{tz_abbr}";

    function updateClock() {{
        try {{
            var now = new Date();
            var timeFmt = new Intl.DateTimeFormat('en-US', {{
                timeZone: TZ, hour: '2-digit', minute: '2-digit',
                second: '2-digit', hour12: false
            }});
            var timeStr = timeFmt.format(now);
            var dateFmt = new Intl.DateTimeFormat('en-US', {{
                timeZone: TZ, weekday: 'long', month: 'long',
                day: 'numeric', year: 'numeric'
            }});
            var dateStr = dateFmt.format(now) + ' (' + LABEL + ')';

            // Walk up from this iframe to parent Streamlit document
            var parentDoc = window.parent ? window.parent.document : document;
            var el1 = parentDoc.getElementById('live-clock');
            var el2 = parentDoc.getElementById('live-date');
            var el3 = parentDoc.getElementById('live-bottom-clock');
            if (el1) el1.textContent = timeStr;
            if (el2) el2.textContent = dateStr;
            if (el3) el3.textContent = timeStr + ' ' + LABEL;
        }} catch(e) {{
            var now2 = new Date();
            var fb = String(now2.getHours()).padStart(2,'0') + ':' +
                     String(now2.getMinutes()).padStart(2,'0') + ':' +
                     String(now2.getSeconds()).padStart(2,'0');
            var parentDoc2 = window.parent ? window.parent.document : document;
            var el = parentDoc2.getElementById('live-clock');
            if (el) el.textContent = fb;
        }}
    }}

    if (window._cid) clearInterval(window._cid);
    window._cid = setInterval(updateClock, 1000);
    updateClock();
}})();
</script>
""", height=0)

# ═══════════════════════════════════════════════════════════════════════
#  LIVE NEWS TICKER
# ═══════════════════════════════════════════════════════════════════════

ticker_html = '<div class="ticker-wrap"><div class="ticker-badge"><span class="live-dot"></span> LIVE</div><div class="ticker-scroll-wrap"><div class="ticker-text">'
for art in ticker_items[:20]:
    t = art.get("title", "").replace("'", "\\'")[:90]
    ticker_html += f"<span>{t}</span>"
ticker_html += '</div></div></div>'
st.markdown(ticker_html, unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════════════
#  BREAKING NEWS (News Ticker Ka Pehla Article)
# ═══════════════════════════════════════════════════════════════════════

breaking_candidates = all_data.get("🔥 Trending Now", [])
if not breaking_candidates:
    for v in all_data.values():
        if v: breaking_candidates = v; break

if breaking_candidates:
    ba = breaking_candidates[0]
    bt = ba.get("title","")[:110]
    bs = ba.get("source","")
    bu = ba.get("url","")
    st.markdown(f"""
    <div class="breaking-banner">
        <span class="breaking-label">🔴 BREAKING</span>
        <span class="breaking-text">{bt}</span>
        <span class="breaking-src">{bs}</span>
        <a href="{bu}" target="_blank" rel="noopener"
           style="color:white;text-decoration:none;font-size:1.2rem;opacity:0.7;font-weight:300;">→</a>
    </div>
    """, unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════════════
#  SEARCH BAR
# ═══════════════════════════════════════════════════════════════════════

c1, c2 = st.columns([4, 1])
with c1:
    search_q = st.text_input("Search", placeholder='Search any country or topic — e.g. "Pakistan", "US politics", "Cricket"...',
                             label_visibility="collapsed")
with c2:
    refresh_clicked = st.button("🔄 Refresh", use_container_width=True)
    if refresh_clicked:
        st.cache_data.clear()
        st.rerun()

# ═══════════════════════════════════════════════════════════════════════
#  VIEW SWITCHER: Categories | Regions
# ═══════════════════════════════════════════════════════════════════════

v1, v2 = st.columns([1, 1])
with v1:
    if st.button("🔥 TRENDING TOPICS", use_container_width=True,
                 type="primary" if st.session_state["view"] == "categories" else "secondary"):
        st.session_state["view"] = "categories"
        st.rerun()
with v2:
    if st.button("🌍 AROUND THE WORLD", use_container_width=True,
                 type="primary" if st.session_state["view"] == "regions" else "secondary"):
        st.session_state["view"] = "regions"
        st.rerun()

st.markdown('<hr class="section-divider">', unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════════════
#  SECTION 1: CATEGORIES / TRENDING
# ═══════════════════════════════════════════════════════════════════════

if st.session_state["view"] == "categories":
    # ── Category Pills ─────────────────────
    cat_cols = st.columns(len(CATEGORIES))
    for i, (label, _) in enumerate(CATEGORIES):
        with cat_cols[i]:
            is_active = st.session_state["active_cat"] == label
            if st.button(label, key=f"cat_{i}", use_container_width=True,
                         type="primary" if is_active else "secondary"):
                st.session_state["active_cat"] = label
                st.rerun()

    st.markdown('<hr class="section-divider">', unsafe_allow_html=True)

    # ── Determine articles to show ─────────
    if search_q:
        articles = fetch_news(search_q, max_results=ARTICLES_PER_CATEGORY)
        source_label = f"Search: {search_q}"
    else:
        active_cat = st.session_state["active_cat"]
        articles = all_data.get(active_cat, [])
        source_label = active_cat

    if not articles:
        st.warning("No news found. Try a different search.")
    else:
        # Section header
        total_sources = len(set(a.get("source","") for a in articles if a.get("source")))
        st.markdown(f"""
        <div class="section-header">
            <h2><span class="accent-bar"></span> {source_label}</h2>
            <span class="hdr-meta">{len(articles)} articles · {total_sources} sources</span>
        </div>
        """, unsafe_allow_html=True)

        # Hero section (top 3)
        hero_arts = articles[:3]
        rest_arts = articles[3:]

        heroes = '<div class="hero-grid">'
        for i, art in enumerate(hero_arts):
            cls = "hero-card hero-main" if i == 0 else "hero-card"
            t = art.get("title",""); s = art.get("source",""); d = art.get("date",""); u = art.get("url","")
            heroes += f"""
            <div class="{cls}" tabindex="0" onclick="window.open('{u}','_blank')" onkeydown="if(event.key==='Enter')window.open('{u}','_blank')">
                <div class="hero-badge"><span class="num">{i+1}</span> TOP STORY</div>
                <div class="hero-title">{t}</div>
                <div class="hero-source"><span class="badge">{s}</span> <span>{SVG_EXT} {d}</span></div>
            </div>"""
        heroes += "</div>"
        st.markdown(heroes, unsafe_allow_html=True)

        # News grid (rest)
        if rest_arts:
            grid = '<div class="news-grid">'
            for i, art in enumerate(rest_arts):
                t = art.get("title",""); sn = art.get("snippet","")[:200]
                s = art.get("source",""); d = art.get("date",""); u = art.get("url","")
                grid += f"""
                <div class="news-card" tabindex="0" onclick="window.open('{u}','_blank')" onkeydown="if(event.key==='Enter')window.open('{u}','_blank')">
                    <div class="nc-num">{i+4}</div>
                    <div class="nc-title">{t}</div>
                    <div class="nc-snippet">{sn}</div>
                    <div class="nc-footer">
                        <span class="src">{s}</span>
                        <span class="date">{d}</span>
                        <a href="{u}" target="_blank" class="nc-link" onclick="event.stopPropagation()">Read {SVG_EXT}</a>
                    </div>
                </div>"""
            grid += "</div>"
            st.markdown(grid, unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════════════
#  SECTION 2: AROUND THE WORLD (Country/Region View)
# ═══════════════════════════════════════════════════════════════════════

elif st.session_state["view"] == "regions":
    st.markdown(f"""
    <div class="section-header">
        <h2><span class="accent-bar"></span> 🌍 Around the World</h2>
        <span class="hdr-meta">{len(ALL_COUNTRIES)} countries</span>
    </div>
    """, unsafe_allow_html=True)

    # ── Country Quick Selector ─────────────
    if not st.session_state.get("selected_country", ""):
        # Show region buttons
        region_cols = st.columns(len(REGIONS))
        for ri, (rname, rcodes) in enumerate(REGIONS):
            with region_cols[ri]:
                if st.button(rname, key=f"reg_{ri}", use_container_width=True):
                    st.session_state["selected_region"] = (rname, rcodes)
                    st.session_state["selected_country"] = ""  # Show country list
                    st.rerun()

        st.markdown('<hr class="section-divider">', unsafe_allow_html=True)

        # Country grid
        region_name, region_codes = st.session_state.get("selected_region", REGIONS[0])
        st.markdown(f"**{region_name}** — Select a country:")
        
        country_grid_html = '<div class="country-grid">'
        for code in region_codes:
            country_grid_html += f'<div class="country-btn" data-code="{code}">{code}</div>'
        country_grid_html += '</div>'
        st.markdown(country_grid_html, unsafe_allow_html=True)

        # Country selection via buttons
        cc = st.columns(8)
        for i, code in enumerate(region_codes):
            with cc[i % 8]:
                if st.button(code, key=f"c_{code}", use_container_width=True):
                    st.session_state["selected_country"] = code
                    st.rerun()

    # ── Show news for selected country ─────
    if st.session_state.get("selected_country", ""):
        sc = st.session_state["selected_country"]
        st.markdown(f"""
        <div style="display:flex;align-items:center;gap:12px;margin-bottom:0.5rem;">
            <span style="font-size:1.5rem;">🇺🇳</span>
            <span style="font-family:'JetBrains Mono',monospace;font-size:1.1rem;font-weight:700;color:var(--text);">{sc}</span>
            <span style="font-size:0.75rem;color:var(--text-muted);">Live News Feed</span>
        </div>
        """, unsafe_allow_html=True)

        cnt_articles = fetch_news(f"{sc} news", max_results=ARTICLES_PER_CATEGORY)

        if not cnt_articles:
            st.warning(f"No news found for {sc}. Try another country.")
        else:
            total_sources = len(set(a.get("source","") for a in cnt_articles if a.get("source")))
            st.markdown(f'<div style="font-size:0.75rem;color:var(--text-muted);margin-bottom:0.8rem;">{len(cnt_articles)} articles · {total_sources} sources</div>', unsafe_allow_html=True)

            # Hero (top 3)
            h = cnt_articles[:3]; r = cnt_articles[3:]
            heroes = '<div class="hero-grid">'
            for i, art in enumerate(h):
                t = art.get("title",""); s = art.get("source",""); d = art.get("date",""); u = art.get("url","")
                cls = "hero-card hero-main" if i == 0 else "hero-card"
                heroes += f"""
                <div class="{cls}" tabindex="0" onclick="window.open('{u}','_blank')" onkeydown="if(event.key==='Enter')window.open('{u}','_blank')">
                    <div class="hero-badge"><span class="num">{i+1}</span> TOP</div>
                    <div class="hero-title">{t}</div>
                    <div class="hero-source"><span class="badge">{s}</span> <span>{SVG_EXT} {d}</span></div>
                </div>"""
            heroes += "</div>"
            st.markdown(heroes, unsafe_allow_html=True)

            if r:
                grid = '<div class="news-grid">'
                for i, art in enumerate(r):
                    t = art.get("title",""); sn = art.get("snippet","")[:200]
                    s = art.get("source",""); d = art.get("date",""); u = art.get("url","")
                    grid += f"""
                    <div class="news-card" tabindex="0" onclick="window.open('{u}','_blank')" onkeydown="if(event.key==='Enter')window.open('{u}','_blank')">
                        <div class="nc-num">{i+4}</div>
                        <div class="nc-title">{t}</div>
                        <div class="nc-snippet">{sn}</div>
                        <div class="nc-footer">
                            <span class="src">{s}</span>
                            <span class="date">{d}</span>
                            <a href="{u}" target="_blank" class="nc-link" onclick="event.stopPropagation()">Read {SVG_EXT}</a>
                        </div>
                    </div>"""
                grid += "</div>"
                st.markdown(grid, unsafe_allow_html=True)

        # Back button
        if st.button("← Back to All Regions", use_container_width=True):
            st.session_state["selected_country"] = ""
            st.rerun()

# ═══════════════════════════════════════════════════════════════════════
#  STATS BAR + EXPLORE + FOOTER + LIGHTBOX MODAL
# ═══════════════════════════════════════════════════════════════════════

all_articles_all = []
for cat_data in all_data.values():
    all_articles_all.extend(cat_data)
total_articles = len(all_articles_all)
unique_sources = len(set(a.get("source","") for a in all_articles_all if a.get("source")))

# Category tags
cat_tags_html = "".join([
    f'<span class="ep-tag"><strong>{c.split()[0]}</strong> {len(all_data.get(c,[]))} articles</span>'
    for c, _ in CATEGORIES
])

# Top sources
top_sources = sorted(
    set(a.get("source","") for a in all_articles_all if a.get("source") and a.get("source") != "News"),
    key=lambda s: -sum(1 for a in all_articles_all if a.get("source")==s)
)[:30]
tags_html = "".join([f'<span class="ep-tag">{s}</span>' for s in top_sources])

# Profile image
_profile_path = os.path.join(os.path.dirname(__file__), "download.png")
_profile_b64 = ""
if os.path.exists(_profile_path):
    with open(_profile_path, "rb") as _f:
        _profile_b64 = base64.b64encode(_f.read()).decode()

profile_src = f"data:image/png;base64,{_profile_b64}" if _profile_b64 else ""

if profile_src:
    avatar_elem    = f'<img src="{profile_src}" class="footer-avatar" alt="Roman Mehmood"/>'
    modal_img_elem = f'<img src="{profile_src}" class="avatar-modal-img" alt="Roman Mehmood"/>'
else:
    avatar_elem    = '<div class="footer-avatar" style="background:linear-gradient(135deg,var(--primary),var(--accent));display:flex;align-items:center;justify-content:center;font-size:1.3rem;color:white;">RM</div>'
    modal_img_elem = '<div class="avatar-modal-img" style="background:linear-gradient(135deg,var(--primary),var(--accent));display:flex;align-items:center;justify-content:center;font-size:3.5rem;color:white;margin:0 auto;">RM</div>'

stats_and_footer_html = f"""
<div class="stats-bar">
    <div class="stats-group">
        <span class="stat-item">
            📰 <strong style="color:var(--text);">{total_articles}+</strong> Articles
            <span class="stat-tooltip">Live articles across all categories</span>
        </span>
        <span class="stat-item">
            🏷️ <strong style="color:var(--primary);">{unique_sources}+</strong> Sources
            <span class="stat-tooltip">Unique news sources indexed</span>
        </span>
        <span class="stat-item">
            🌍 <strong style="color:var(--text);">{len(ALL_COUNTRIES)}+</strong> Countries
            <span class="stat-tooltip">193 UN member countries covered</span>
        </span>
    </div>
    <div style="display:flex;align-items:center;gap:12px;">
        <button class="explore-btn" id="explore-toggle" type="button">▼ See More / Explore</button>
        <div style="display:flex;align-items:center;gap:6px;font-family:var(--font-mono);font-size:0.75rem;font-weight:600;color:var(--text);">
            <span style="display:inline-block;width:7px;height:7px;background:var(--green);border-radius:50%;box-shadow:0 0 8px var(--green);"></span>
            <span id="live-bottom-clock">--:--:-- {tz_abbr}</span>
        </div>
    </div>
</div>

<div class="explore-panel" id="explore-panel">
    <div class="ep-title">📊 News Coverage by Category</div>
    <div class="ep-tags" style="margin-bottom:1rem;">{cat_tags_html}</div>
    <div class="ep-title">🌐 Top News Sources ({len(top_sources)}+)</div>
    <div class="ep-tags" style="margin-bottom:1rem;">{tags_html}</div>
    <div class="ep-title">🌍 150+ Countries Coverage Across 7 Regions</div>
    <div class="ep-tags">
        <span class="ep-tag">🇺🇸 North America (11)</span>
        <span class="ep-tag">🇪🇺 Europe (37)</span>
        <span class="ep-tag">🌏 Asia (21)</span>
        <span class="ep-tag">🌍 Middle East (15)</span>
        <span class="ep-tag">🌍 Africa (41)</span>
        <span class="ep-tag">🌎 Oceania (11)</span>
        <span class="ep-tag">🌎 South America (12)</span>
    </div>
</div>

<div class="app-footer">
    <div class="footer-content">
        <div class="footer-avatar-wrap" id="profile-avatar-trigger" tabindex="0" role="button" aria-label="View Roman Mehmood Profile">
            {avatar_elem}
            <div class="avatar-hover-hint">🔍 Click to enlarge photo</div>
        </div>
        <div class="footer-name">Developed by <span class="highlight">Roman Mehmood</span></div>
        <div class="footer-title">AI Engineer · World News Channel v2.0</div>
        <div class="footer-copyright">© {now.year} World News Channel — All Rights Reserved</div>
    </div>
</div>

<div id="avatar-modal" class="avatar-modal" role="dialog" aria-label="Profile photo lightbox">
    <div class="avatar-modal-content" id="avatar-modal-card">
        <span class="avatar-modal-close" id="modal-close-btn">&times;</span>
        {modal_img_elem}
        <div class="avatar-modal-name">Roman Mehmood</div>
        <div class="avatar-modal-title">AI Engineer · World News Channel Creator</div>
        <div class="avatar-modal-desc">Specializing in Stateful AI Agents & Real-Time Intelligence Platforms</div>
    </div>
</div>
"""
st.markdown(stats_and_footer_html, unsafe_allow_html=True)

# ── JS: Direct element binding via components.html() iframe ──────────
js_code = f"""
<script>
(function() {{
    var pd = window.parent.document;
    var TZ = "{tz_name}";
    var LABEL = "{tz_abbr}";

    // ── Clock ─────────────────────────────────────────────────────────
    function tick() {{
        try {{
            var now = new Date();
            var t = new Intl.DateTimeFormat('en-US', {{
                timeZone: TZ, hour: '2-digit', minute: '2-digit',
                second: '2-digit', hour12: false
            }}).format(now);
            var d = new Intl.DateTimeFormat('en-US', {{
                timeZone: TZ, weekday: 'long', month: 'long',
                day: 'numeric', year: 'numeric'
            }}).format(now) + ' (' + LABEL + ')';
            var e1 = pd.getElementById('live-clock');       if (e1) e1.textContent = t;
            var e2 = pd.getElementById('live-date');        if (e2) e2.textContent = d;
            var e3 = pd.getElementById('live-bottom-clock');if (e3) e3.textContent = t + ' ' + LABEL;
        }} catch(err) {{
            var fb = new Date();
            var s = String(fb.getHours()).padStart(2,'0') + ':' +
                    String(fb.getMinutes()).padStart(2,'0') + ':' +
                    String(fb.getSeconds()).padStart(2,'0');
            var e1 = pd.getElementById('live-clock');       if (e1) e1.textContent = s;
            var e3 = pd.getElementById('live-bottom-clock');if (e3) e3.textContent = s + ' ' + LABEL;
        }}
    }}
    if (window._wcnClockTimer) clearInterval(window._wcnClockTimer);
    window._wcnClockTimer = setInterval(tick, 1000);
    tick();

    // ── Helper: open modal ────────────────────────────────────────────
    function openModal() {{
        var modal = pd.getElementById('avatar-modal');
        if (!modal) return;
        if (modal.parentNode !== pd.body) pd.body.appendChild(modal);
        modal.style.cssText = 'display:flex !important;position:fixed;top:0;left:0;' +
            'width:100vw;height:100vh;z-index:2147483647;' +
            'background:rgba(8,11,18,0.92);backdrop-filter:blur(12px);' +
            'align-items:center;justify-content:center;';
    }}
    function closeModal() {{
        var modal = pd.getElementById('avatar-modal');
        if (modal) modal.style.display = 'none';
    }}
    function toggleExplorePanel() {{
        var panel = pd.getElementById('explore-panel');
        var btn   = pd.getElementById('explore-toggle');
        if (!panel) return;
        if (panel.style.display === 'block' || panel.classList.contains('show')) {{
            panel.style.display = 'none';
            panel.classList.remove('show');
            if (btn) btn.textContent = '\\u25bc See More / Explore';
        }} else {{
            panel.style.display = 'block';
            panel.classList.add('show');
            if (btn) btn.textContent = '\\u25b2 Show Less';
        }}
    }}
    function toggleTheme() {{
        var docEl = pd.documentElement;
        var cur = docEl.getAttribute('data-theme') || 'dark';
        var nxt = cur === 'dark' ? 'light' : 'dark';
        docEl.setAttribute('data-theme', nxt);
        try {{ sessionStorage.setItem('wcn-theme', nxt); }} catch(e) {{}}
        var btn = pd.getElementById('theme-toggle');
        if (btn) btn.innerHTML = nxt === 'dark'
            ? '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/></svg>'
            : '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="5"/><line x1="12" y1="1" x2="12" y2="3"/><line x1="12" y1="21" x2="12" y2="23"/><line x1="4.22" y1="4.22" x2="5.64" y2="5.64"/><line x1="18.36" y1="18.36" x2="19.78" y2="19.78"/><line x1="1" y1="12" x2="3" y2="12"/><line x1="21" y1="12" x2="23" y2="12"/><line x1="4.22" y1="19.78" x2="5.64" y2="18.36"/><line x1="18.36" y1="5.64" x2="19.78" y2="4.22"/></svg>';
    }}

    // ── Direct bind to elements (retry until found) ───────────────────
    function bindAll() {{
        // Explore toggle
        var exploreBtn = pd.getElementById('explore-toggle');
        if (exploreBtn && !exploreBtn._wcnBound) {{
            exploreBtn._wcnBound = true;
            exploreBtn.addEventListener('click', function(e) {{
                e.stopPropagation(); e.preventDefault();
                toggleExplorePanel();
            }}, true);
        }}

        // Profile avatar trigger
        var avatarTrigger = pd.getElementById('profile-avatar-trigger');
        if (avatarTrigger && !avatarTrigger._wcnBound) {{
            avatarTrigger._wcnBound = true;
            avatarTrigger.addEventListener('click', function(e) {{
                e.stopPropagation(); e.preventDefault();
                openModal();
            }}, true);
        }}

        // Modal close button
        var closeBtn = pd.getElementById('modal-close-btn');
        if (closeBtn && !closeBtn._wcnBound) {{
            closeBtn._wcnBound = true;
            closeBtn.addEventListener('click', function(e) {{
                e.stopPropagation(); e.preventDefault();
                closeModal();
            }}, true);
        }}

        // Modal backdrop
        var modal = pd.getElementById('avatar-modal');
        if (modal && !modal._wcnBound) {{
            modal._wcnBound = true;
            modal.addEventListener('click', function(e) {{
                if (e.target === modal) closeModal();
            }}, true);
        }}

        // Theme toggle
        var themeBtn = pd.getElementById('theme-toggle');
        if (themeBtn && !themeBtn._wcnBound) {{
            themeBtn._wcnBound = true;
            themeBtn.addEventListener('click', function(e) {{
                e.stopPropagation(); e.preventDefault();
                toggleTheme();
            }}, true);
        }}
    }}

    // Escape key to close modal
    if (!pd._wcnEscBound) {{
        pd._wcnEscBound = true;
        pd.addEventListener('keydown', function(e) {{
            if (e.key === 'Escape') closeModal();
        }});
    }}

    // Restore theme
    try {{
        var saved = sessionStorage.getItem('wcn-theme') || 'dark';
        pd.documentElement.setAttribute('data-theme', saved);
    }} catch(e) {{}}

    // Retry binding every 500ms (Streamlit re-renders elements)
    bindAll();
    setInterval(bindAll, 500);

}})();
</script>
"""
components.html(js_code, height=0)




