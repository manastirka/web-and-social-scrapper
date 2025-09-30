"""Minimal HTML parsing helpers without external dependencies."""
from __future__ import annotations

from dataclasses import dataclass, field
from html.parser import HTMLParser
from typing import Dict, Iterable, List, Optional


@dataclass
class HTMLNode:
    tag: str
    attrs: Dict[str, str]
    children: List["HTMLNode"] = field(default_factory=list)
    text_parts: List[str] = field(default_factory=list)
    parent: Optional["HTMLNode"] = None

    def get_text(self) -> str:
        pieces: List[str] = []
        for part in self.text_parts:
            stripped = part.strip()
            if stripped:
                pieces.append(stripped)
        for child in self.children:
            if child.tag in {"script", "style", "noscript"}:
                continue
            text = child.get_text()
            if text:
                pieces.append(text)
        return " ".join(pieces)


class TreeBuilder(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.root = HTMLNode(tag="document", attrs={})
        self.current = self.root
        self.nodes: List[HTMLNode] = []
        self._skip_depth = 0

    def handle_starttag(self, tag: str, attrs: List[tuple[str, Optional[str]]]) -> None:
        attrs_dict = {name: value or "" for name, value in attrs}
        node = HTMLNode(tag=tag, attrs=attrs_dict, parent=self.current)
        self.current.children.append(node)
        self.nodes.append(node)
        if tag in {"script", "style", "noscript"}:
            self._skip_depth += 1
        else:
            self.current = node

    def handle_endtag(self, tag: str) -> None:
        if tag in {"script", "style", "noscript"} and self._skip_depth:
            self._skip_depth -= 1
            return
        if self.current.parent is not None:
            self.current = self.current.parent

    def handle_data(self, data: str) -> None:
        if self._skip_depth:
            return
        self.current.text_parts.append(data)


def parse_html(html: str) -> TreeBuilder:
    parser = TreeBuilder()
    parser.feed(html)
    return parser


def match_selector(node: HTMLNode, selector: str) -> bool:
    selector = selector.strip()
    if not selector:
        return False

    tag = None
    class_name = None
    node_id = None

    if selector.startswith("#"):
        node_id = selector[1:]
    elif selector.startswith("."):
        class_name = selector[1:]
    else:
        if "." in selector:
            tag, class_name = selector.split(".", 1)
        else:
            tag = selector

    if tag and node.tag != tag:
        return False
    if node_id and node.attrs.get("id") != node_id:
        return False
    if class_name:
        classes = node.attrs.get("class", "").split()
        if class_name not in classes:
            return False
    return True


def select(node: HTMLNode, selector: str) -> List[HTMLNode]:
    matches: List[HTMLNode] = []

    def walk(current: HTMLNode) -> None:
        for child in current.children:
            if match_selector(child, selector):
                matches.append(child)
            walk(child)

    walk(node)
    return matches


def find_first(node: HTMLNode, tag: str) -> Optional[HTMLNode]:
    if node.tag == tag:
        return node
    for child in node.children:
        found = find_first(child, tag)
        if found is not None:
            return found
    return None


def find_meta(node: HTMLNode, name: str) -> Optional[str]:
    for child in node.children:
        if child.tag == "meta" and child.attrs.get("name") == name:
            return child.attrs.get("content", "")
        result = find_meta(child, name)
        if result:
            return result
    return None
