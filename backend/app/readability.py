"""Article fetching & readability extraction."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

import httpx
import trafilatura


@dataclass
class ExtractedArticle:
    title: str
    author: str
    byline: str
    text: str
    html: str
    excerpt: str
    word_count: int
    error: str = ""


USER_AGENT = (
    "Mozilla/5.0 (compatible; RetainBot/0.1; +https://github.com/retain-app/retain) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
)


def _excerpt(text: str, n: int = 240) -> str:
    text = " ".join(text.split())
    return text[:n].rstrip() + ("…" if len(text) > n else "")


def _favicon_for(url: str) -> str:
    try:
        from urllib.parse import urlparse

        p = urlparse(url)
        if p.netloc:
            return f"https://www.google.com/s2/favicons?domain={p.netloc}&sz=64"
    except Exception:
        pass
    return ""


def fetch_article(url: str, timeout: float = 20.0) -> ExtractedArticle:
    """Download a URL and extract a clean, readable version."""
    try:
        with httpx.Client(
            follow_redirects=True,
            timeout=timeout,
            headers={"User-Agent": USER_AGENT},
        ) as client:
            resp = client.get(url)
            resp.raise_for_status()
            html = resp.text
    except Exception as exc:  # noqa: BLE001
        return ExtractedArticle(
            title="", author="", byline="", text="", html="",
            excerpt="", word_count=0, error=f"Failed to fetch URL: {exc}",
        )

    try:
        doc = trafilatura.bare_extraction(
            html,
            include_comments=False,
            include_tables=True,
            with_metadata=True,
            url=url,
            as_dict=True,
        )
    except Exception:
        doc = None

    if not doc or not doc.get("text"):
        return ExtractedArticle(
            title="", author="", byline="", text="", html="",
            excerpt="", word_count=0,
            error="Could not extract readable content from this page.",
        )

    text = doc.get("text") or ""
    title = doc.get("title") or ""
    author = doc.get("author") or ""
    hostname = doc.get("hostname") or ""
    byline = ", ".join([x for x in [author, hostname] if x])
    excerpt = _excerpt(text)
    word_count = len(text.split())

    return ExtractedArticle(
        title=title,
        author=author,
        byline=byline,
        text=text,
        html="",  # plain text path; UI renders text
        excerpt=excerpt,
        word_count=word_count,
    )


favicon_for = _favicon_for