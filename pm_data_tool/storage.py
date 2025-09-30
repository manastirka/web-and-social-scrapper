"""Utilities for persisting and loading scraped data."""
from __future__ import annotations

import csv
import json
from dataclasses import asdict, is_dataclass
from pathlib import Path
from typing import List, Sequence


def _normalize_records(records: Sequence) -> List[dict]:
    normalized = []
    for record in records:
        if is_dataclass(record):
            normalized.append(asdict(record))
        elif isinstance(record, dict):
            normalized.append(record)
        else:
            raise TypeError(f"Unsupported record type: {type(record)!r}")
    return normalized


def save_jsonl(records: Sequence, path: Path) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    normalized = _normalize_records(records)
    with path.open("w", encoding="utf-8") as fh:
        for row in normalized:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    return path


def save_csv(records: Sequence, path: Path) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    normalized = _normalize_records(records)
    if not normalized:
        path.write_text("", encoding="utf-8")
        return path

    fieldnames = sorted({key for record in normalized for key in record.keys()})
    with path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        for row in normalized:
            writer.writerow(row)
    return path


def load_jsonl(path: Path) -> List[dict]:
    path = Path(path)
    data = []
    with path.open("r", encoding="utf-8") as fh:
        for line in fh:
            if line.strip():
                data.append(json.loads(line))
    return data


def load_csv(path: Path) -> List[dict]:
    path = Path(path)
    with path.open("r", encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh)
        return list(reader)


__all__ = ["save_jsonl", "save_csv", "load_jsonl", "load_csv"]
