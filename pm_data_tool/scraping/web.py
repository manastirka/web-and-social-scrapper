"""Utilities for scraping general websites without external dependencies."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, Iterable, Optional
from urllib.request import Request, urlopen

from .html_utils import find_first, find_meta, parse_html, select


@dataclass
class WebPage:
    """Representation of a scraped web page."""

    url: str
    title: str
    text: str
    metadata: Dict[str, str] = field(default_factory=dict)


def fetch_html(url: str, *, timeout: int = 15, headers: Optional[Dict[str, str]] = None) -> str:
    """Fetch the raw HTML for ``url`` using :mod:`urllib`."""

    default_headers = {
        "User-Agent": (
            "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
            "(KHTML, like Gecko) Chrome/116.0 Safari/537.36"
        )
    }
    all_headers = {**default_headers, **(headers or {})}
    request = Request(url, headers=all_headers)
    with urlopen(request, timeout=timeout) as response:  # type: ignore[arg-type]
        charset = response.headers.get_content_charset() or "utf-8"
        return response.read().decode(charset, errors="ignore")


def clean_text(text: str) -> str:
    """Normalize whitespace and strip newlines."""

    return " ".join(text.split())


def extract_text(html: str, *, selectors: Optional[Iterable[str]] = None) -> Dict[str, str]:
    """Extract visible text and metadata from the provided HTML."""

    parser = parse_html(html)
    root = parser.root

    if selectors:
        text_parts = []
        for selector in selectors:
            nodes = select(root, selector)
            text_parts.extend(node.get_text() for node in nodes)
    else:
        text_parts = [root.get_text()]
    text = clean_text(" ".join(part for part in text_parts if part))

    title_node = find_first(root, "title")
    title = title_node.get_text() if title_node else ""
    description = find_meta(root, "description") or ""

    return {
        "title": title,
        "description": description,
        "text": text,
    }


def scrape_url(url: str, *, selectors: Optional[Iterable[str]] = None) -> WebPage:
    """Scrape ``url`` and return a :class:`WebPage`."""

    html = fetch_html(url)
    extracted = extract_text(html, selectors=selectors)
    return WebPage(url=url, title=extracted["title"], text=extracted["text"], metadata={
        "description": extracted["description"],
    })


__all__ = ["WebPage", "fetch_html", "extract_text", "scrape_url"]
