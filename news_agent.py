"""
News Search Agent v1.1
========================
LangChain & LangGraph Agent that searches LIVE news by country name.
FREE — no API keys required.

Uses Google News RSS + optional DuckDuckGo for web search.
Falls back gracefully if an LLM (OpenAI / Ollama / Groq) is not available.

Usage:
    python news_agent.py "Japan"
    python news_agent.py                   # interactive mode
"""

import os
import json
import re
import sys
import html
from datetime import datetime, timezone
from typing import Annotated, Sequence, TypedDict
from urllib.parse import quote
import operator

# ── LangChain / LangGraph ──────────────────────────────────────────────
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage
from langchain_core.tools import tool
from langgraph.graph import StateGraph, END, START
from langgraph.prebuilt import ToolNode
from langgraph.checkpoint.memory import MemorySaver

# ── News fetching (free, no API key) ───────────────────────────────────
try:
    import feedparser
except ImportError:
    print("⚠ feedparser not installed. Run: pip install feedparser")
    raise SystemExit(1)

# ── Optional DuckDuckGo for supplementary search ───────────────────────
try:
    from duckduckgo_search import DDGS
    HAVE_DDG = True
except ImportError:
    HAVE_DDG = False


# ═══════════════════════════════════════════════════════════════════════
# 1.  STATE SCHEMA
# ═══════════════════════════════════════════════════════════════════════

class NewsState(TypedDict):
    """State that flows through the graph nodes."""
    messages:     Annotated[Sequence[BaseMessage], operator.add]
    country:      str              # Target country extracted from user input
    news_results: list            # Raw search results (list of dicts)
    summary:      str              # Formatted final summary


# ═══════════════════════════════════════════════════════════════════════
# 2.  NEWS FETCHERS  (pure functions, reusable)
# ═══════════════════════════════════════════════════════════════════════

def fetch_news_google(country: str, max_results: int = 10) -> list[dict]:
    """Fetch news via Google News RSS — free, no API key needed."""
    query = quote(f"{country} news 2026")
    url = (
        f"https://news.google.com/rss/search?q={query}"
        f"&hl=en-US&gl=US&ceid=US:en"
    )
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


def fetch_news_google_topic(country: str, topic: str = "", max_results: int = 10) -> list[dict]:
    """Fetch news by topic via Google News RSS sections.

    Topics: WORLD, NATION, BUSINESS, TECHNOLOGY, ENTERTAINMENT, SPORTS, SCIENCE, HEALTH
    """
    # Country-specific topic search
    query_parts = [country]
    if topic:
        query_parts.append(topic)
    query = quote(" ".join(query_parts))
    url = (
        f"https://news.google.com/rss/search?q={query}"
        f"&hl=en-US&gl=US&ceid=US:en"
    )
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


def fetch_news_ddg(country: str, max_results: int = 10) -> list[dict]:
    """Fallback: DuckDuckGo news search."""
    if not HAVE_DDG:
        return []
    try:
        with DDGS() as ddgs:
            results = list(ddgs.news(keywords=f"{country} news 2026", max_results=max_results))
        return [
            {
                "title":  r.get("title", ""),
                "body":   r.get("body", ""),
                "date":   r.get("date", ""),
                "source": r.get("source", ""),
                "url":    r.get("url", ""),
            }
            for r in results
        ]
    except Exception:
        return []


def _fmt_date(raw: str) -> str:
    """Parse RSS date into a short readable form."""
    if not raw:
        return ""
    try:
        # Google News RSS: "Tue, 28 Jul 2026 14:30:00 GMT"
        dt = datetime.strptime(raw.rsplit(" ", 1)[0], "%a, %d %b %Y %H:%M:%S")
        return dt.strftime("%b %d, %Y")
    except (ValueError, IndexError):
        return raw[:20]


def _extract_source(raw: str) -> str:
    """Clean up source name."""
    if not raw:
        return ""
    # Remove domain-like suffixes sometimes included
    return re.sub(r"\s*\(.*?\)\s*$", "", raw).strip()


# ═══════════════════════════════════════════════════════════════════════
# 3.  LANGCHAIN TOOLS
# ═══════════════════════════════════════════════════════════════════════

@tool
def search_news(query: str, max_results: int = 10) -> str:
    """Search the web for current news articles about a topic or country.

    Uses Google News RSS (free, no API key). Returns structured JSON with
    title, body snippet, date, source, and URL.

    Args:
        query: Search query (e.g. 'latest news Canada' or 'AI regulation 2026')
        max_results: Number of results (1-20)
    """
    articles = fetch_news_google(query, max_results=max_results)

    # Fallback to DDG if Google returns nothing
    if not articles:
        articles = fetch_news_ddg(query, max_results=max_results)

    if not articles:
        return json.dumps({"status": "no_results", "query": query, "results": []})
    return json.dumps({"status": "ok", "query": query, "results": articles}, indent=2)


@tool
def search_web(query: str, max_results: int = 5) -> str:
    """General web search for supplementary information.

    Uses DuckDuckGo. Good for facts like 'capital of France' or
    'population of Japan'.

    Args:
        query: The search query
        max_results: Number of text results (1-10)
    """
    if not HAVE_DDG:
        return json.dumps({"status": "unavailable", "message":
                           "DuckDuckGo search not installed. Use search_news instead."})
    try:
        with DDGS() as ddgs:
            results = list(ddgs.text(keywords=query, max_results=max_results))
        simplified = [
            {"title": r.get("title", ""), "body": r.get("body", ""), "href": r.get("href", "")}
            for r in results
        ]
        return json.dumps({"status": "ok", "results": simplified}, indent=2)
    except Exception as e:
        return json.dumps({"status": "error", "message": str(e)})


tools = [search_news, search_web]
tools_by_name = {t.name: t for t in tools}


# ═══════════════════════════════════════════════════════════════════════
# 4.  LLM  (tries multiple backends)
# ═══════════════════════════════════════════════════════════════════════

_llm = None

# 4a.  OpenAI
api_key = os.environ.get("OPENAI_API_KEY", "")
if api_key:
    try:
        from langchain_openai import ChatOpenAI
        _llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.3, api_key=api_key)
        print("✓ Using OpenAI (gpt-4o-mini)")
    except Exception:
        _llm = None

# 4b.  Ollama (local)
if _llm is None:
    try:
        import urllib.request
        urllib.request.urlopen("http://localhost:11434/api/tags", timeout=2)
        from langchain_ollama import ChatOllama
        _llm = ChatOllama(model="llama3.2", temperature=0.3)
        print("✓ Using Ollama (llama3.2 local)")
    except Exception:
        _llm = None

# 4c.  Groq (free tier)
if _llm is None:
    groq_key = os.environ.get("GROQ_API_KEY", "")
    if groq_key:
        try:
            from langchain_groq import ChatGroq
            _llm = ChatGroq(model="llama-3.3-70b-versatile", temperature=0.3, api_key=groq_key)
            print("✓ Using Groq (llama-3.3-70b)")
        except Exception:
            _llm = None

USE_FALLBACK = _llm is None
if USE_FALLBACK:
    print("ℹ No LLM available — running in rule-based mode.")
    print("  Set OPENAI_API_KEY or GROQ_API_KEY, or run Ollama for AI summaries.")

model = _llm.bind_tools(tools) if _llm else None


# ═══════════════════════════════════════════════════════════════════════
# 5.  GRAPH NODES
# ═══════════════════════════════════════════════════════════════════════

SYSTEM_PROMPT = """You are a helpful news assistant with access to two tools:

1.  search_news  — searches for LATEST NEWS articles (use this for current events).
2.  search_web   — general web search (use for facts / context about a country).

When the user mentions a country:
  - First call search_news for "latest news <country> 2026"
  - If the user asks about a specific topic (e.g. "technology news in Japan"),
    search for that combination.
  - Summarise the news in a clear, structured format with source + date.

Be friendly, concise, and always cite sources."""


def agent_node(state: NewsState):
    """LLM-powered agent node — decides tool calls or direct response."""
    messages = state["messages"]

    # ── LLM path ────────────────────────────────────────────────
    if model and not USE_FALLBACK:
        full_messages = [SystemMessage(content=SYSTEM_PROMPT)] + list(messages)
        response = model.invoke(full_messages)
        return {"messages": [response]}

    # ── Rule-based fallback ─────────────────────────────────────
    last_msg = messages[-1] if messages else None
    if isinstance(last_msg, HumanMessage):
        country = last_msg.content.strip()
        # Remove common prefixes
        for prefix in ["news about ", "news from ", "in ", "for ", "about "]:
            if country.lower().startswith(prefix):
                country = country[len(prefix):]
                break
        ai_msg = AIMessage(
            content="",
            tool_calls=[{
                "name": "search_news",
                "args": {"query": f"latest news {country} 2026", "max_results": 12},
                "id": "call_news_1",
            }]
        )
        return {"messages": [ai_msg], "country": country}

    return {"messages": [AIMessage(content="Sorry, I didn't understand that.")]}


def tool_executor_node(state: NewsState):
    """Execute tool calls and collect structured results."""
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

    return {
        "messages": [AIMessage(content="(tool results collected)")],
        "news_results": results,
    }


def summarizer_node(state: NewsState):
    """Human-friendly summary from raw tool results."""
    news_results = state.get("news_results", [])
    country = state.get("country", "")

    if not country:
        country = "the specified country"

    # Flatten all articles from all tool calls
    articles = []
    for nr in news_results:
        try:
            data = json.loads(nr["result"])
            if data.get("status") == "ok":
                articles.extend(data.get("results", []))
        except (json.JSONDecodeError, TypeError, KeyError):
            continue

    if not articles:
        summary = (
            f"🌍 **No news articles found for {country}** right now.\n\n"
            f"Tips:\n"
            f"• Try a different spelling (e.g. 'UK' instead of 'United Kingdom')\n"
            f"• Add a topic (e.g. 'technology news in Japan')\n"
            f"• Check back later for fresh articles"
        )
    else:
        lines = [
            "━" * 50,
            f"  📰  Latest News — {country}",
            f"  {datetime.now(timezone.utc).strftime('%B %d, %Y at %H:%M UTC')}",
            "━" * 50,
        ]
        for i, article in enumerate(articles[:10], 1):
            title = article.get("title", "Untitled").strip()
            body = article.get("body", "").strip()
            source = article.get("source", "").strip()
            date = article.get("date", "").strip()
            url = article.get("url", "").strip()

            lines.append("")
            lines.append(f"  [{i}]  {title}")
            if body:
                snippet = body[:250] + "…" if len(body) > 250 else body
                # Clean HTML tags
                snippet = re.sub(r"<[^>]+>", "", snippet)
                lines.append(f"       {snippet}")
            meta = []
            if source:
                meta.append(f"Source: {source}")
            if date:
                meta.append(f"Date: {date}")
            if meta:
                lines.append(f"       {' | '.join(meta)}")
            if url:
                lines.append(f"       🔗 {url}")

        lines.append("")
        lines.append("━" * 50)
        lines.append(f"  📊 {len(articles)} articles found. Showing top {min(10, len(articles))}.")
        lines.append("━" * 50)
        summary = "\n".join(lines)

    return {"messages": [AIMessage(content=summary)], "summary": summary}


# ═══════════════════════════════════════════════════════════════════════
# 6.  ROUTING
# ═══════════════════════════════════════════════════════════════════════

def should_continue(state: NewsState) -> str:
    """After agent node: route to tools or END."""
    messages = state["messages"]
    if not messages:
        return END
    last = messages[-1]
    if hasattr(last, 'tool_calls') and last.tool_calls:
        return "tools"
    return END


# ═══════════════════════════════════════════════════════════════════════
# 7.  BUILD GRAPH
# ═══════════════════════════════════════════════════════════════════════

workflow = StateGraph(NewsState)

workflow.add_node("agent",      agent_node)
workflow.add_node("tools",      tool_executor_node)
workflow.add_node("summarizer", summarizer_node)

workflow.add_edge(START, "agent")
workflow.add_conditional_edges("agent", should_continue, ["tools", END])
workflow.add_edge("tools", "summarizer")
workflow.add_edge("summarizer", END)

memory = MemorySaver()
app = workflow.compile(checkpointer=memory)


# ═══════════════════════════════════════════════════════════════════════
# 8.  CLI
# ═══════════════════════════════════════════════════════════════════════

def ask_news(country: str, thread_id: str = "news-session-1") -> str:
    """Ask the agent for news about a country. Returns the final summary."""
    config = {"configurable": {"thread_id": thread_id}}
    inputs = {"messages": [HumanMessage(content=country)]}

    final_summary = ""
    for event in app.stream(inputs, config):
        for node_name, output in event.items():
            for msg in output.get("messages", []):
                if isinstance(msg, AIMessage) and msg.content:
                    # Summarizer output is the final answer
                    if node_name == "summarizer":
                        final_summary = msg.content
                    # Also catch if agent responds directly
                    elif "━" in str(msg.content):
                        final_summary = msg.content
    return final_summary


def interactive_loop():
    """Interactive REPL."""
    print()
    print("=" * 58)
    print("  🌍  NEWS AGENT  —  LangGraph + Google News RSS")
    print("  Type a country name to get the latest news.")
    print("  Commands:  /quit  /clear  /help")
    print("=" * 58)

    config = {"configurable": {"thread_id": "news-interactive"}}

    while True:
        try:
            user_input = input("\n  ❯ ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n  Goodbye!")
            break

        if not user_input:
            continue

        cmd = user_input.lower().split()[0] if user_input else ""

        if cmd in ("/quit", "/exit", "/q"):
            print("  Goodbye!")
            break
        if cmd == "/clear":
            os.system("cls" if os.name == "nt" else "clear")
            continue
        if cmd in ("/help", "/h"):
            print("  Just type a country name (e.g. 'Brazil', 'Japan').")
            print("  I'll search Google News and summarise the results.")
            print("  /clear  — clear screen")
            print("  /quit   — exit")
            continue

        # Run the graph
        inputs = {"messages": [HumanMessage(content=user_input)]}
        print()

        for event in app.stream(inputs, config):
            for node_name, output in event.items():
                for msg in output.get("messages", []):
                    if isinstance(msg, AIMessage) and msg.content:
                        if "━" in msg.content:
                            print(msg.content)


# ═══════════════════════════════════════════════════════════════════════
# 9.  MAIN
# ═══════════════════════════════════════════════════════════════════════

def main():
    if len(sys.argv) > 1:
        country = " ".join(sys.argv[1:])
        print(f"🔍 Searching for latest news about: {country}")
        print()
        result = ask_news(country)
        if result:
            print(result)
        else:
            # Fallback: stream everything
            config = {"configurable": {"thread_id": "news-cli"}}
            inputs = {"messages": [HumanMessage(content=country)]}
            for event in app.stream(inputs, config):
                for node_name, output in event.items():
                    for msg in output.get("messages", []):
                        if isinstance(msg, AIMessage) and msg.content:
                            if "━" in msg.content or "Article" in msg.content:
                                print(msg.content)
    else:
        interactive_loop()


if __name__ == "__main__":
    main()
