#!/usr/bin/env python3
"""Reproducible evaluation runner for IndicBench.

Separates tokenization efficiency (UTF-8 bytes per token / chars per token)
from semantic/idiomatic accuracy and literal-trap detection.
"""

from __future__ import annotations

import argparse
import json
import unicodedata
from collections import defaultdict
from pathlib import Path
from typing import Any


def tokenize_words(text: str) -> set[str]:
    """Retain combining marks in Indic writing. This measures word overlap only."""
    words = []
    for ch in unicodedata.normalize("NFC", text.casefold()):
        group = unicodedata.category(ch)[0]
        words.append(ch if group in {"L", "N", "M"} else " ")
    return set("".join(words).split())


def jaccard_similarity(a: str, b: str) -> float:
    ta = tokenize_words(a)
    tb = tokenize_words(b)
    if not ta or not tb:
        return 0.0
    return len(ta & tb) / len(ta | tb)


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as f:
        for line_no, line in enumerate(f, start=1):
            stripped = line.strip()
            if not stripped:
                continue
            try:
                item = json.loads(stripped)
                if not isinstance(item, dict):
                    raise ValueError(f"{path}:{line_no}: expected an object")
                items.append(item)
            except json.JSONDecodeError as exc:
                raise ValueError(f"{path}:{line_no}: invalid JSON: {exc}") from exc
    if not items:
        raise ValueError(f"{path}: no records")
    return items


def validate(rows: list[dict[str, Any]], predictions: bool = False) -> dict[str, dict[str, Any]]:
    records = {}
    required = ("id", "prediction") if predictions else (
        "id", "language", "script", "category", "source_text", "reference_meaning", "annotator_notes"
    )
    for i, row in enumerate(rows, 1):
        for key in required:
            if not isinstance(row.get(key), str) or not row[key].strip():
                raise ValueError(f"Record {i}: missing or empty {key}")
        item_id = row["id"]
        if item_id in records:
            raise ValueError(f"Duplicate id {item_id}")
        if predictions:
            count = row.get("token_count")
            if type(count) is not int or count <= 0:
                raise ValueError(f"{item_id}: token_count must be a positive integer")
        else:
            trap = row.get("literal_trap")
            if not isinstance(trap, str) or (trap.strip() and trap.strip() == row["reference_meaning"].strip()):
                raise ValueError(f"{item_id}: invalid literal_trap")
            if row["category"] not in {"idiom", "cultural", "math_explanation"}:
                raise ValueError(f"{item_id}: unsupported category")
        records[item_id] = row
    return records


def evaluate(dataset_path: Path, predictions_path: Path) -> dict[str, Any]:
    dataset = load_jsonl(dataset_path)
    expected = validate(dataset)
    preds = validate(load_jsonl(predictions_path), predictions=True)
    if preds.keys() != expected.keys():
        raise ValueError(f"Prediction IDs differ. Missing {sorted(expected.keys()-preds.keys())}, "
                         f"unexpected {sorted(preds.keys()-expected.keys())}")

    by_lang: dict[str, list[dict[str, Any]]] = defaultdict(list)
    by_cat: dict[str, list[dict[str, Any]]] = defaultdict(list)
    scored_items: list[dict[str, Any]] = []

    for item in dataset:
        item_id = item["id"]
        pred_row = preds[item_id]
        prediction = pred_row["prediction"]
        token_count = pred_row["token_count"]

        ref_score = jaccard_similarity(prediction, item["reference_meaning"])
        trap = item.get("literal_trap", "")
        trap_score = jaccard_similarity(prediction, trap) if trap else 0.0
        literal_trap_triggered = bool(trap and trap_score > ref_score and trap_score >= 0.25)

        src_bytes = len(item["source_text"].encode("utf-8"))
        src_chars = len(item["source_text"])
        bytes_per_token = round(src_bytes / token_count, 3)
        chars_per_token = round(src_chars / token_count, 3)

        row_result = {
            "id": item_id,
            "language": item["language"],
            "category": item["category"],
            "semantic_overlap": round(ref_score, 4),
            "literal_trap_overlap": round(trap_score, 4),
            "has_literal_trap": bool(trap.strip()),
            "literal_trap_triggered": literal_trap_triggered,
            "token_count": token_count,
            "bytes_per_token": bytes_per_token,
            "chars_per_token": chars_per_token,
        }
        scored_items.append(row_result)
        by_lang[item["language"]].append(row_result)
        by_cat[item["category"]].append(row_result)

    def summarize(rows: list[dict[str, Any]]) -> dict[str, Any]:
        n = len(rows)
        if n == 0:
            return {"count": 0}
        traps = [r for r in rows if r["has_literal_trap"]]
        return {
            "count": n,
            "trap_items": len(traps),
            "mean_semantic_overlap": round(sum(r["semantic_overlap"] for r in rows) / n, 4),
            "literal_trap_rate": round(
                sum(r["literal_trap_triggered"] for r in traps) / len(traps), 4
            ) if traps else None,
            "mean_bytes_per_token": round(sum(r["bytes_per_token"] for r in rows) / n, 3),
            "mean_chars_per_token": round(sum(r["chars_per_token"] for r in rows) / n, 3),
        }

    return {
        "metric_note": "semantic_overlap is lexical Jaccard only. Human review is required for meaning.",
        "overall": summarize(scored_items),
        "by_language": {k: summarize(v) for k, v in sorted(by_lang.items())},
        "by_category": {k: summarize(v) for k, v in sorted(by_cat.items())},
        "items": scored_items,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate predictions on IndicBench.")
    parser.add_argument("--dataset", type=Path, required=True)
    parser.add_argument("--predictions", type=Path, required=True)
    parser.add_argument("--out", type=Path, default=None)
    args = parser.parse_args()

    report = evaluate(args.dataset, args.predictions)
    rendered = json.dumps(report, indent=2, ensure_ascii=False)
    if args.out is not None:
        args.out.write_text(rendered + "\n", encoding="utf-8")
    print(rendered)


if __name__ == "__main__":
    main()
