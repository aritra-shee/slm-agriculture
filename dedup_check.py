#!/usr/bin/env python3
"""Simple deduplication and train/test overlap checker for JSONL records."""

from __future__ import annotations

import argparse
import json
import re
import unicodedata
from pathlib import Path
from typing import Any


def normalize_text(text: str) -> str:
    norm = unicodedata.normalize("NFKC", text).casefold()
    return re.sub(r"\s+", " ", norm).strip()


def record_key(row: dict[str, Any]) -> str:
    parts = [
        normalize_text(str(row.get("query", ""))),
        normalize_text(str(row.get("snippet", ""))),
        normalize_text(str(row.get("crop", ""))),
        normalize_text(str(row.get("query_category", ""))),
    ]
    return " || ".join(parts)


def load_rows(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with path.open(encoding="utf-8") as f:
        for line in f:
            if line.strip():
                rows.append(json.loads(line))
    return rows


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split_a", type=Path, help="first JSONL file (e.g. train or parser_eval)")
    parser.add_argument("split_b", type=Path, nargs="?", help="optional second JSONL file (e.g. test)")
    args = parser.parse_args()

    rows_a = load_rows(args.split_a)
    keys_a = [record_key(r) for r in rows_a]
    unique_a = set(keys_a)
    print(f"{args.split_a}: total={len(rows_a)}, unique_normalized={len(unique_a)}, removed_dups={len(rows_a) - len(unique_a)}")

    if args.split_b:
        rows_b = load_rows(args.split_b)
        keys_b = [record_key(r) for r in rows_b]
        unique_b = set(keys_b)
        overlap = unique_a & unique_b
        print(f"{args.split_b}: total={len(rows_b)}, unique_normalized={len(unique_b)}, removed_dups={len(rows_b) - len(unique_b)}")
        print(f"overlap_count={len(overlap)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())