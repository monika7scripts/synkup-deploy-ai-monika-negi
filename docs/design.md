# DESIGN: how you build it, before you build it

**Spec it implements:** `docs/spec.md` (commit d23896c) · **Track:** Extract

## 1. The flow, one line per step
01-inputs/*.txt  →  read_notice()  →  extract_notice()  →  apply_rules_and_flags()  →  validate_schema()  →  outputs/*.json

## 2. Components

| Component | File | Input | Output | How it can fail |
|---|---|---|---|---|
| Reader | `src/extract.py::read_notice` | Path to `.txt` placement notice | Raw UTF-8 text string | Missing file, unreadable path, or empty notice text |
| Extractor | `src/extract.py::extract_notice` | Raw text + `source_file` | 13-field raw dictionary (`None`/`[]` in v0.1; `gemini-3.5-flash-lite` in v1.0) | Model timeout, API 404/429/5xx, or malformed JSON |
| Rules & Flags | `src/extract.py::apply_rules_and_flags` | Raw text + extracted dict | Normalized dict with regex URLs, dates, deduplicated city list, and `flags` | Unusual date/URL format or multi-role brochure text |
| Validator | `tests/test_extract.py` | Output dictionary | Pass/fail check on all 13 required keys | Missing required key or wrong field type |

## 3. Where you use the model, and where you do not

| Field or decision | Rule or model | Why | What breaks it |
|---|---|---|---|
| `source_file` | Rule | Exact relative filename passed by caller | Renamed or moved input file |
| `company_name`, `roles`, `location`, `ctc_raw`, `ctc_min_lpa`, `ctc_max_lpa`, `stipend_raw`, `stipend_monthly_inr` | Small model (`gemini-3.5-flash-lite`) | Free-form notice layouts vary too much for pure regex | Heavy table layouts or 9-role brochures (out of scope) |
| `deadline_date` | Rule (regex parser) | Dates follow predictable patterns and should never be guessed | Ambiguous text like "ASAP" or "by Friday" |
| `apply_link`, `company_website` | Rule (regex URL classifier) | URLs are deterministic strings; regex avoids hallucinated links | Broken or shortened URLs without `http(s)://` |
| `flags` (`salary_missing`, `apply_link_missing`, `deadline_missing`, `parse_partial`) | Rule | Exact presence/absence checks on the validated output | Upstream extractor returning a placeholder string instead of `null` |

**Model:** `gemini-3.5-flash-lite`, temperature `0.0`. · **Prompt lives in:** `src/prompt.txt`. · **What enforces the output shape:** Key-set and type validator in `tests/test_extract.py` (matching the 13-field JSON schema in `docs/spec.md`).

## 4. Where you check the output

Nothing downstream consumes output before it passes the 13-key check in `tests/test_extract.py` and the rule-based flag pass. If the model returns invalid JSON or misses required keys, the tool retries once on transient errors and otherwise returns `null` for unparsed fields with `"parse_partial"` added to `flags` instead of crashing or guessing.

## 5. Data

1. **Where inputs live:** Raw placement notice `.txt` files in `01-inputs/` (e.g., `01-inputs/input_1.txt`).
2. **What the tool stores:** Extracted 13-field JSON outputs in `outputs/` and golden benchmark pairs in `evals/golden/` (`ordinary_chicmic.json`, `awkward_mindseekers.json`).
3. **What the tool never stores:** Student personal data, passwords, phone numbers, or API keys (`.env` is gitignored).
4. **What the tool caches, and for how long:** Nothing cached in `v0.1`/`v1.0`—each notice runs fresh for reproducible evals.

## 6. Expected cost and speed

- **Estimated tokens per input:** ~400–800 input tokens, ~150–250 output tokens.
- **Estimated cost per input:** ₹0.004–₹0.03 per notice (capped at ₹5.00 max per run).
- **Estimated speed:** ~1–2 seconds per notice via `gemini-3.5-flash-lite`.
- **Measure on:** Day 14.
- **First change if too slow or expensive:** Truncate boilerplate footer text before calling the model and handle URL/date/location deduplication entirely in Python regex.

## 7. One alternative you rejected

Rejected a multi-agent pipeline (separate LLM calls for classification, extraction, and validation) because a single thin `src/extract.py` function with deterministic Python post-processing is much easier to test end-to-end, fails predictably, and keeps cost well under the ₹5.00 run cap.

## 8. Open questions

- How accurately does `gemini-3.5-flash-lite` normalize messy tabular locations and CTC ranges in `awkward_mindseekers.json`? *(Day 12–13)*
- Does the single-retry cap handle transient rate limits without exceeding the 2s target? *(Day 14)*

---

## AI draft → my changes

- **Drafted with:** Gemini, to organize my existing `docs/spec.md` rules, `gemini-3.5-flash-lite` plan, and `src/extract.py` stub into the Day 11 template.
- **What I changed, and why:**
  - Replaced generic field examples with my exact 13-field schema and 4 flags (`salary_missing`, `apply_link_missing`, `deadline_missing`, `parse_partial`) from `docs/spec.md`.
  - Kept the Day 11 `src/extract.py` stub returning `null`/`[]` for model fields until the API prompt is wired up so `pytest` passes deterministically right now.
- **What the AI got wrong or missed here:** Initially drafted a simplified 5-section outline instead of this full 8-section template with the Data, Cost/Speed, and AI draft sections.
- **The one line in this file I would defend hardest:** Missing or unparseable fields return `null` with an explicit flag in `flags` rather than letting the model guess.
