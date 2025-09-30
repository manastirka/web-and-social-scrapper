"""Helpers for scraping social media feeds without external dependencies."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional
from urllib.request import Request, urlopen

from .html_utils import parse_html, select


def _collect_text(node, selector: Optional[str]) -> str:
    if node is None:
        return ""
    if selector:
        matches = select(node, selector)
        if matches:
            return matches[0].get_text()
        return ""
    return node.get_text()


@dataclass
class SocialPost:
    """A normalized representation of a scraped social media post."""

    source: str
    content: str
    metadata: Dict[str, str] = field(default_factory=dict)


def scrape_feed(
    url: str,
    *,
    post_selector: str,
    content_selector: Optional[str] = None,
    author_selector: Optional[str] = None,
    timestamp_selector: Optional[str] = None,
    extra_fields: Optional[Dict[str, str]] = None,
    timeout: int = 15,
    headers: Optional[Dict[str, str]] = None,
) -> List[SocialPost]:
    """Scrape a generic social feed using simplified CSS selectors."""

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
        html = response.read().decode(charset, errors="ignore")

    parser = parse_html(html)
    root = parser.root
    posts: List[SocialPost] = []

    for node in select(root, post_selector):
        content = _collect_text(node, content_selector)
        author = _collect_text(node, author_selector)
        timestamp = _collect_text(node, timestamp_selector)
        metadata = {
            "author": author,
            "timestamp": timestamp,
        }
        if extra_fields:
            for key, selector in extra_fields.items():
                metadata[key] = _collect_text(node, selector)
        posts.append(SocialPost(source=url, content=content, metadata=metadata))

    return posts


__all__ = ["SocialPost", "scrape_feed"]
