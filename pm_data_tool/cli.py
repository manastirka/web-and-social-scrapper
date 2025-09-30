"""Command line interface for the product manager data tool."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import List

from .chatbot import Chatbot
from .scraping.social import scrape_feed
from .scraping.web import scrape_url
from .storage import load_csv, load_jsonl, save_csv, save_jsonl


def command_scrape_web(args: argparse.Namespace) -> None:
    pages = []
    for url in args.urls:
        page = scrape_url(url, selectors=args.selectors)
        pages.append({
            "url": page.url,
            "title": page.title,
            "description": page.metadata.get("description", ""),
            "text": page.text,
        })
    _write_output(pages, args.output, args.format)


def command_scrape_social(args: argparse.Namespace) -> None:
    posts = scrape_feed(
        url=args.url,
        post_selector=args.post_selector,
        content_selector=args.content_selector,
        author_selector=args.author_selector,
        timestamp_selector=args.timestamp_selector,
    )
    normalized = [
        {
            "source": post.source,
            "content": post.content,
            **{k: v for k, v in post.metadata.items() if v},
        }
        for post in posts
    ]
    _write_output(normalized, args.output, args.format)


def command_chat(args: argparse.Namespace) -> None:
    records = []
    for path in args.files:
        path = Path(path)
        if path.suffix == ".jsonl":
            records.extend(load_jsonl(path))
        elif path.suffix == ".csv":
            records.extend(load_csv(path))
        else:
            raise SystemExit(f"Unsupported file type: {path.suffix}")

    chatbot = Chatbot.from_records(records, text_key=args.text_key)
    print("Chatbot ready. Type your questions and press Enter. Ctrl+C to exit.\n")
    try:
        while True:
            question = input("You: ")
            answer = chatbot.ask(question, top_k=args.top_k)
            print(f"\nAssistant:\n{answer}\n")
    except (KeyboardInterrupt, EOFError):
        print("\nConversation ended.")


def _write_output(data: List[dict], output: Path, fmt: str) -> None:
    if not output:
        print(json.dumps(data, indent=2, ensure_ascii=False))
        return

    path = Path(output)
    if fmt == "jsonl":
        save_jsonl(data, path)
    elif fmt == "csv":
        save_csv(data, path)
    else:
        raise SystemExit(f"Unsupported format: {fmt}")

    print(f"Saved {len(data)} records to {path}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Scrape websites and social feeds, then chat with the data.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    web_parser = subparsers.add_parser("scrape-web", help="Scrape one or more web pages.")
    web_parser.add_argument("urls", nargs="+", help="URLs to scrape.")
    web_parser.add_argument("--selectors", nargs="*", help="Optional simplified CSS selectors to focus extraction.")
    web_parser.add_argument("--output", type=Path, help="Optional path to save the data.")
    web_parser.add_argument("--format", choices=["jsonl", "csv"], default="jsonl", help="Output format.")
    web_parser.set_defaults(func=command_scrape_web)

    social_parser = subparsers.add_parser("scrape-social", help="Scrape a social feed using simplified CSS selectors.")
    social_parser.add_argument("url", help="URL of the feed or public page.")
    social_parser.add_argument("--post-selector", required=True, help="Selector for each post container.")
    social_parser.add_argument("--content-selector", help="Selector for the post content.")
    social_parser.add_argument("--author-selector", help="Selector for the author/user name.")
    social_parser.add_argument("--timestamp-selector", help="Selector for the post timestamp.")
    social_parser.add_argument("--output", type=Path, help="Optional path to save the data.")
    social_parser.add_argument("--format", choices=["jsonl", "csv"], default="jsonl", help="Output format.")
    social_parser.set_defaults(func=command_scrape_social)

    chat_parser = subparsers.add_parser("chat", help="Chat with previously scraped data.")
    chat_parser.add_argument("files", nargs="+", help="Paths to JSONL or CSV data files.")
    chat_parser.add_argument("--text-key", default="text", help="Field containing the text to index.")
    chat_parser.add_argument("--top-k", type=int, default=3, help="Number of matching documents to surface in answers.")
    chat_parser.set_defaults(func=command_chat)

    return parser


def main(argv: List[str] | None = None) -> None:
    parser = build_parser()
    args = parser.parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()
