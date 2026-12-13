#!/usr/bin/env python3
"""Reproducible evaluation runner for IndicBench.

Separates tokenization efficiency (UTF-8 bytes per token / chars per token)
from semantic/idiomatic accuracy and literal-trap detection.
"""

from __future__ import annotations

import argparse
import json
import re
from collections import defaultdict
from pathlib import Path
from typing import Any


def tokenize_words(text: str) -> set[str]:
    return set(re.findall(r"[a-z0-9]+", text.lower()))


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
                items.append(json.loads(stripped))
            except json.JSONDecodeError as exc:
                raise ValueError(f"{path}:{line_no}: invalid JSON: {exc}") from exc
    return items


def evaluate(dataset_path: Path, predictions_path: Path) -> dict[str, Any]:
    dataset = load_jsonl(dataset_path)
    preds_list = load_jsonl(predictions_path)
    preds = {row["id"]: row for row in preds_list}

    by_lang: dict[str, list[dict[str, Any]]] = defaultdict(list)
    by_cat: dict[str, list[dict[str, Any]]] = defaultdict(list)
    scored_items: list[dict[str, Any]] = []

    for item in dataset:
        item_id = item["id"]
        pred_row = preds.get(item_id, {"prediction": "", "token_count": 0})
        prediction = str(pred_row.get("prediction", ""))
        token_count = int(pred_row.get("token_count", 0))

        ref_score = jaccard_similarity(prediction, item["reference_meaning"])
        trap = item.get("literal_trap", "")
        trap_score = jaccard_similarity(prediction, trap) if trap else 0.0
        literal_trap_triggered = bool(trap and trap_score > ref_score and trap_score >= 0.25)

        src_bytes = len(item["source_text"].encode("utf-8"))
        src_chars = len(item["source_text"])
        bytes_per_token = round(src_bytes / token_count, 3) if token_count > 0 else 0.0
        chars_per_token = round(src_chars / token_count, 3) if token_count > 0 else 0.0

        row_result = {
            "id": item_id,
            "language": item["language"],
            "category": item["category"],
            "semantic_overlap": round(ref_score, 4),
            "literal_trap_overlap": round(trap_score, 4),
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
        return {
            "count": n,
            "mean_semantic_overlap": round(sum(r["semantic_overlap"] for r in rows) / n, 4),
            "literal_trap_rate": round(
                sum(1 for r in rows if r["literal_trap_triggered"]) / n, 4
            ),
            "mean_bytes_per_token": round(sum(r["bytes_per_token"] for r in rows) / n, 3),
            "mean_chars_per_token": round(sum(r["chars_per_token"] for r in rows) / n, 3),
        }

    return {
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
