"""Create a private, blind review sheet without reference answers or model names."""
import argparse
import csv
from pathlib import Path
from eval_indic import evaluate, load_jsonl


def export(dataset, predictions, target):
    evaluate(dataset, predictions)
    answers = {row["id"]: row["prediction"] for row in load_jsonl(predictions)}
    def cell(value):
        return "'" + value if value.lstrip().startswith(("=", "+", "-", "@")) else value
    with target.open("x", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["item", "language", "reviewer", "meaning", "literal_trap", "source", "output"])
        for row in load_jsonl(dataset):
            writer.writerow([cell(row["id"]), cell(row["language"]), "", "", "",
                             cell(row["source_text"]), cell(answers[row["id"]])])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ["dataset", "predictions", "target"]:
        parser.add_argument(name, type=Path)
    export(**vars(parser.parse_args()))
