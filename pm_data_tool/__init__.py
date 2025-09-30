"""Product manager data tool for scraping and chatting with insights."""

from .chatbot import Chatbot, ChatMessage
from .scraping.social import SocialPost, scrape_feed
from .scraping.web import WebPage, scrape_url
from .storage import load_csv, load_jsonl, save_csv, save_jsonl

__all__ = [
    "Chatbot",
    "ChatMessage",
    "SocialPost",
    "scrape_feed",
    "WebPage",
    "scrape_url",
    "load_csv",
    "load_jsonl",
    "save_csv",
    "save_jsonl",
]
