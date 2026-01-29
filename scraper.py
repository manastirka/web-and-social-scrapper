"""
Simple Web Scraper
A minimal example demonstrating basic web scraping with Python.
"""

import urllib.request
import re
from html.parser import HTMLParser


class LinkExtractor(HTMLParser):
    """Extract all links from HTML content."""

    def __init__(self):
        super().__init__()
        self.links = []

    def handle_starttag(self, tag, attrs):
        if tag == 'a':
            for name, value in attrs:
                if name == 'href' and value:
                    self.links.append(value)


def fetch_page(url):
    """Fetch HTML content from a URL."""
    try:
        with urllib.request.urlopen(url, timeout=10) as response:
            return response.read().decode('utf-8')
    except Exception as e:
        print(f"Error fetching {url}: {e}")
        return None


def extract_links(html):
    """Extract all links from HTML content."""
    parser = LinkExtractor()
    parser.feed(html)
    return parser.links


def extract_title(html):
    """Extract the page title from HTML content."""
    match = re.search(r'<title>(.*?)</title>', html, re.IGNORECASE | re.DOTALL)
    return match.group(1).strip() if match else None


def scrape(url):
    """Scrape a URL and return basic information."""
    print(f"Scraping: {url}")

    html = fetch_page(url)
    if not html:
        return None

    title = extract_title(html)
    links = extract_links(html)

    return {
        'url': url,
        'title': title,
        'link_count': len(links),
        'links': links[:10]  # First 10 links only
    }


if __name__ == '__main__':
    # Example usage
    result = scrape('https://example.com')

    if result:
        print(f"\nTitle: {result['title']}")
        print(f"Total links found: {result['link_count']}")
        print("\nFirst 10 links:")
        for link in result['links']:
            print(f"  - {link}")
