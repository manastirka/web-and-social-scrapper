"""Lightweight chatbot for discussing scraped data."""
from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass, field
from typing import Dict, Iterable, List, Sequence


_TOKEN_PATTERN = re.compile(r"[A-Za-z0-9_]+")


def tokenize(text: str) -> List[str]:
    return [token.lower() for token in _TOKEN_PATTERN.findall(text)]


@dataclass
class ChatMessage:
    """A single message in the chat history."""

    role: str
    content: str


@dataclass
class Chatbot:
    """A retrieval-based chatbot over a text corpus."""

    documents: Sequence[str]
    context_metadata: Sequence[dict] = field(default_factory=list)

    def __post_init__(self) -> None:
        if not self.documents:
            raise ValueError("Chatbot requires at least one document.")

        self.documents = list(self.documents)
        self.context_metadata = list(self.context_metadata)
        self.doc_tokens = [tokenize(doc) for doc in self.documents]
        self.vocabulary = sorted({token for tokens in self.doc_tokens for token in tokens})
        self.idf = self._compute_idf(self.doc_tokens)
        self.doc_vectors = [self._compute_tfidf(tokens, self.idf) for tokens in self.doc_tokens]
        self.history: List[ChatMessage] = []

    @staticmethod
    def _compute_idf(documents: List[List[str]]) -> Dict[str, float]:
        n_docs = len(documents)
        doc_freq: Counter[str] = Counter()
        for tokens in documents:
            doc_freq.update(set(tokens))
        return {term: math.log((1 + n_docs) / (1 + freq)) + 1.0 for term, freq in doc_freq.items()}

    @staticmethod
    def _compute_tfidf(tokens: List[str], idf: Dict[str, float]) -> Dict[str, float]:
        counts = Counter(tokens)
        vector: Dict[str, float] = {}
        if not counts:
            return vector
        total = sum(counts.values())
        for term, freq in counts.items():
            tf = freq / total
            vector[term] = tf * idf.get(term, 0.0)
        return vector

    @staticmethod
    def _cosine_similarity(vec_a: Dict[str, float], vec_b: Dict[str, float]) -> float:
        if not vec_a or not vec_b:
            return 0.0
        common_terms = set(vec_a.keys()) & set(vec_b.keys())
        numerator = sum(vec_a[term] * vec_b[term] for term in common_terms)
        if numerator == 0.0:
            return 0.0
        norm_a = math.sqrt(sum(value * value for value in vec_a.values()))
        norm_b = math.sqrt(sum(value * value for value in vec_b.values()))
        if not norm_a or not norm_b:
            return 0.0
        return numerator / (norm_a * norm_b)

    @classmethod
    def from_records(cls, records: Iterable[dict], *, text_key: str = "text") -> "Chatbot":
        documents = []
        metadata = []
        for record in records:
            text = record.get(text_key)
            if not text:
                continue
            documents.append(str(text))
            metadata.append({k: v for k, v in record.items() if k != text_key})
        if not documents:
            raise ValueError("No records with the provided text key were found.")
        return cls(documents=documents, context_metadata=metadata)

    def ask(self, question: str, *, top_k: int = 3) -> str:
        """Return an answer synthesized from the top matching documents."""

        if not question.strip():
            raise ValueError("Question cannot be empty.")

        question_tokens = tokenize(question)
        question_vector = self._compute_tfidf(question_tokens, self.idf)
        scores = [self._cosine_similarity(question_vector, doc_vector) for doc_vector in self.doc_vectors]

        if not any(score > 0 for score in scores):
            answer = "I could not find relevant information in the scraped data."
        else:
            indexed_scores = sorted(enumerate(scores), key=lambda item: item[1], reverse=True)[:top_k]
            snippets = []
            for idx, score in indexed_scores:
                if score <= 0:
                    continue
                snippet = self.documents[idx]
                metadata = self.context_metadata[idx] if idx < len(self.context_metadata) else {}
                prefix = " | ".join(
                    f"{key}: {value}" for key, value in metadata.items() if value
                )
                if prefix:
                    snippets.append(f"[{prefix}] {snippet}")
                else:
                    snippets.append(snippet)
            answer = "\n\n".join(snippets) if snippets else "I could not find relevant information in the scraped data."

        self.history.append(ChatMessage(role="user", content=question))
        self.history.append(ChatMessage(role="assistant", content=answer))
        return answer

    def clear(self) -> None:
        self.history.clear()


__all__ = ["Chatbot", "ChatMessage"]
