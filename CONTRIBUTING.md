# Contributing to IndicBench

We welcome verified native-speaker contributions across all Indic languages (`te`, `hi`, `ta`, `kn`, `ml`, `bn`, `mr`, `gu`, `pa`, `or`, `as`).

## Item Schema (`JSONL`)

Each line must be a valid JSON object with:
- `id`: unique string (e.g. `"te-idiom-001"`)
- `language`: ISO 639-1 code (`"te"`, `"hi"`, etc.)
- `script`: `"Telugu"`, `"Devanagari"`, etc.
- `category`: `"idiom"` | `"cultural"` | `"math_explanation"`
- `source_text`: native-script prompt/expression
- `literal_trap`: common wrong word-for-word translation (for idioms/cultural items)
- `reference_meaning`: accurate idiomatic meaning or mathematical explanation
- `annotator_notes`: brief verification note from a native speaker

## Quality Rules
1. Never use machine-translated synthetic examples as ground truth.
2. Every item should be reviewed by at least one independent native speaker.
3. Keep `literal_trap` distinct from `reference_meaning` so evaluation can detect literal-translation failures.

## Independent review

Send a separate fresh export to two fluent adult reviewers per language. Explain that participation is voluntary. Do not include names, contacts or sensitive material. Give each row a reviewer code, meaning (correct, partial, wrong or unclear) and literal_trap (yes, no or na). Use na for items without a literal trap. Reviewers should explain the intended meaning in their own words before seeing the key. Flag disputed items for adjudication and review translation accuracy separately from mathematical correctness. Leave disputed items out of any verified subset until resolved. Publish only entries for which you have permission. Neither a seed note nor a generated sheet implies human sign-off.
