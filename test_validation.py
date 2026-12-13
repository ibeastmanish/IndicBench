from pathlib import Path
import json
import tempfile
import unittest

from eval_indic import evaluate, load_jsonl, tokenize_words, validate

ROOT = Path(__file__).parent
DATA = ROOT / "data/seed_indicbench.jsonl"
BASE = ROOT / "examples/baseline_predictions.jsonl"


class ValidationTests(unittest.TestCase):
    def test_indic_combining_marks(self):
        self.assertEqual(tokenize_words("పాలు పాలు!"), {"పాలు"})
        self.assertEqual(tokenize_words("मेरा घर"), {"मेरा", "घर"})

    def test_unique_ids(self):
        row = load_jsonl(DATA)[0]
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            validate([row, row])

    def test_no_coercion_of_counts(self):
        for count in (-1, 0, True, "2", 1.4, None):
            with self.assertRaisesRegex(ValueError, "positive integer"):
                validate([dict(id="src", prediction="text", token_count=count)], True)

    def test_missing_and_extra_predictions(self):
        rows = load_jsonl(BASE)
        rows[0]["id"] = "mismatch"
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "test.jsonl"
            path.write_text("\n".join(map(json.dumps, rows)), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Missing.*unexpected"):
                evaluate(DATA, path)

    def test_only_eligible_traps(self):
        out = evaluate(DATA, BASE)
        self.assertEqual(out["overall"]["trap_items"], 3)
        self.assertEqual(out["overall"]["literal_trap_rate"], 0.3333)
        self.assertIsNone(out["by_category"]["math_explanation"]["literal_trap_rate"])


class ReviewTests(unittest.TestCase):
    def test_export_is_blinded_and_exclusive(self):
        import csv
        from review import export
        with tempfile.TemporaryDirectory() as d:
            output = Path(d) / "review.csv"
            export(DATA, BASE, output)
            with output.open(encoding="utf-8-sig", newline="") as f:
                rows = list(csv.DictReader(f))
            self.assertEqual(len(rows), 6)
            self.assertTrue(all(not row["reviewer"] and not row["meaning"] for row in rows))
            self.assertNotIn("reference_meaning", rows[0])
            self.assertNotIn("annotator_notes", rows[0])
            with self.assertRaises(FileExistsError):
                export(DATA, BASE, output)
