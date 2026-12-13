# IndicBench

**IndicBench** is an open, reproducible benchmark evaluating how AI systems handle **Indian-language idioms, culturally specific expressions, and mathematical explanations**, while separating **tokenization efficiency** from **translation / reasoning accuracy**.

## Design Principles

1. **Tokenization vs. Accuracy Separation:** Measures `bytes_per_token` (or `chars_per_token` / fertility) independently from semantic accuracy so bloated subword splits aren't conflated with reasoning errors.
2. **Multi-Language Extensible Schema:** Starts with Telugu (`te`) and Hindi (`hi`) seed items and provides a contributor template + validation script for native speakers across Tamil (`ta`), Kannada (`kn`), Bengali (`bn`), Marathi (`mr`), Malayalam (`ml`), and Gujarati (`gu`).
3. **Reproducible Evaluation:** `eval_indic.py` runs deterministic scoring on model prediction JSONL files and produces a transparent breakdown by language, category (`idiom`, `cultural`, `math_explanation`), and tokenization fertility.

## Quick Start

```bash
python3 eval_indic.py --dataset data/seed_indicbench.jsonl --predictions examples/baseline_predictions.jsonl --out report.json
```

## Contributing Native-Speaker Items

See [CONTRIBUTING.md](CONTRIBUTING.md) for annotation guidelines (literal gloss vs. idiomatic meaning, cultural context, and step-by-step math explanations).

## License

MIT
