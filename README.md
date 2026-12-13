# IndicBench

Six draft Telugu and Hindi items for testing a multilingual evaluation workflow. The bundled predictions and counts are examples. They are not measured model performance or independent human judgments.

## Evaluate

Run with Python 3.10+ and the standard library.

```sh
python3 -m unittest discover -v
python3 eval_indic.py --dataset data/seed_indicbench.jsonl --predictions examples/baseline_predictions.jsonl --out sample_report.json
python3 review.py data/seed_indicbench.jsonl examples/baseline_predictions.jsonl review-sheet.csv
```

Each JSONL prediction needs a matching unique ID, nonempty prediction and positive integer token_count for the source text. Supply counts for one tokenizer at a time. Record model, tokenizer version, language, prompt and special-token policy alongside any real run. Use the same output language as the reference for lexical comparison. The review exporter creates a new file and refuses to overwrite existing work.

## Interpretation

- The legacy field `semantic_overlap` is the Jaccard overlap of distinct, case-folded words. It keeps Indic combining marks. It cannot establish meaning, translation quality or mathematical correctness. For example, changing a sign could leave word overlap unchanged.
- A literal trap is flagged if its overlap exceeds reference overlap and reaches 0.25. The denominator is only items with a trap. No eligible traps gives JSON null. Earlier versions divided by all examples.
- Bytes and Unicode code points per source token use the provided counts. They do not explain translation failures.
- Keep completed reviews private. See [the review guide](CONTRIBUTING.md).

MIT
