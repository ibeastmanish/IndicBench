import unittest
from pathlib import Path
from eval_indic import evaluate


class IndicBenchTests(unittest.TestCase):
    def test_baseline_evaluation_separates_tokenization_and_traps(self) -> None:
        root = Path(__file__).parent
        report = evaluate(
            root / "data" / "seed_indicbench.jsonl",
            root / "examples" / "baseline_predictions.jsonl",
        )
        self.assertEqual(report["overall"]["count"], 6)
        self.assertIn("te", report["by_language"])
        self.assertIn("hi", report["by_language"])
        # te-idiom-002 in baseline intentionally triggers the literal trap
        te_idiom_2 = next(i for i in report["items"] if i["id"] == "te-idiom-002")
        self.assertTrue(te_idiom_2["literal_trap_triggered"])
        self.assertGreater(te_idiom_2["bytes_per_token"], 0.0)


if __name__ == "__main__":
    unittest.main()
