# Product Manager Data Tool

This repository contains a lightweight toolkit that helps product managers pull insights from the web and social media, then converse with the collected information through a retrieval-based chatbot.

## Features

- **Website scraping** powered by the Python standard library with optional (simplified) CSS-like selectors to focus extraction.
- **Social feed scraping** with configurable selectors to normalize posts from pages, embeds, or exported HTML.
- **Flexible storage** helpers to save or load JSON Lines and CSV datasets.
- **Retrieval chatbot** that uses TF-IDF similarity (implemented locally) to surface the most relevant snippets in response to a question.
- **Command line interface** that ties everything together.

## Getting Started

1. Create and activate a virtual environment (Python 3.10+).

   ```bash
   python -m venv .venv
   source .venv/bin/activate
   ```

2. Install the project (and optional test dependencies).

   ```bash
   pip install -e .
   # Optional: install pytest for running tests
   pip install pytest
   ```

## Usage

### Scrape Websites

```bash
python -m pm_data_tool.cli scrape-web https://example.com --output data/web.jsonl
```

Add `--selectors` with CSS selectors if you want to focus on specific regions (e.g., `.article-body`).

### Scrape Social Feeds

Provide selectors to isolate posts, content, authors, and timestamps. Selectors support tag names, `.class`, `#id`, or `tag.class` patterns.

```bash
python -m pm_data_tool.cli scrape-social "https://example.com/community" \
  --post-selector ".post" \
  --content-selector ".post-body" \
  --author-selector ".author" \
  --timestamp-selector "time" \
  --output data/social.jsonl
```

### Chat with the Data

Combine the exported files (JSONL or CSV) and launch the chatbot.

```bash
python -m pm_data_tool.cli chat data/web.jsonl data/social.jsonl --top-k 2
```

Ask questions in the terminal and the assistant will respond with the most relevant snippets.

## Testing

Run automated tests with `pytest`:

```bash
pytest
```

## Notes

- Respect website and platform terms of service before scraping.
- The social feed scraper operates purely on HTML and is best suited to public pages, exports, or internal tooling.
- The chatbot does not connect to external LLM APIs; it operates entirely on local TF-IDF similarity.
