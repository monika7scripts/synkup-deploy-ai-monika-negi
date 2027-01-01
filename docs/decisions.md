# DECISIONS: every choice, and why

## Spec review (day 10)

**Who read the spec:** Cohort peer (Extract / Retrieve track) · **Questions they had to ask:** What happens when a placement notice has multiple roles or omits the application deadline?

**What I fixed:** Documented in `docs/spec.md` that missing fields return `null` with explicit flags (`salary_missing`, `apply_link_missing`, `deadline_missing`, `parse_partial`) rather than guessing, and kept multi-role brochures out of scope for v1.0.

## Rule or model, per field (day 14)

| Field | Rule, small model or large model | Why |
|---|---|---|
| `source_file` | Rule | Exact filename passed by caller; deterministic |
| `company_name` | Small model (`gemini-3.5-flash-lite`) | Appears in varied headers and layouts across PDFs |
| `roles` | Small model (`gemini-3.5-flash-lite`) | Job titles are written many ways across notices |
| `location` | Small model (`gemini-3.5-flash-lite`) | Can appear in table cells or body prose |
| `ctc_raw` | Small model (`gemini-3.5-flash-lite`) | Formats vary (`LPA`, `Rs 6,00,000 p.a.`, ranges) |
| `ctc_min_lpa` / `ctc_max_lpa` | Small model (`gemini-3.5-flash-lite`) | Needs context to separate CTC from internship stipend |
| `stipend_raw` / `stipend_monthly_inr` | Small model (`gemini-3.5-flash-lite`) | Written as `10K per month`, `₹10,000`, etc. |
| `deadline_date` | Rule (regex) | Dates follow fixed patterns and should never be guessed |
| `apply_link` | Rule (regex URL) | Deterministic string match; avoids copying homepage URLs |
| `company_website` | Rule (regex URL) | Footer URLs are easy to isolate with regex |
| `cgpa` | Rule (regex) | Fixed numeric pattern (`\d+(?:\.\d{1,2})?`); verified by 4 unit tests |
| `flags` | Rule | Exact null/presence checks on validated output |

---

### Decision: Single thin `src/extract.py` with Pydantic validation · d11–d13

**What I chose:** One entry file (`src/extract.py`) calling `gemini-3.5-flash-lite` (`temperature=0.0`) with `src/prompt.txt`, validated by Pydantic `NoticeExtraction.model_validate_json()`, with 1 retry and a `shape_invalid` flag on failure.

**What else I considered:** A multi-agent pipeline with separate LLM calls for classification, extraction, and validation.

**Why this one:** Much cheaper (~₹0.016 per input), faster (~1.4s per input), easier to test end-to-end with `pytest`, and fails predictably with explicit flags.

**What it cost:** Slightly less flexibility on messy 9-role brochures (`input_4.txt`, `input_5.txt`), which require manual review or future splitting.

**Would I do it again?** Yes—it got a working, testable pipeline running fast and kept schema errors easy to catch.

---

### Decision: Rules for URLs, dates, CGPA, and flags · d14

**What I chose:** Regex/Python rules instead of asking the model to extract `cgpa`, `deadline_date`, `apply_link`, `company_website`, and `flags`.

**What else I considered:** Sending all 13+ fields to `gemini-3.5-flash-lite` in a single prompt with no rule checks.

**Why this one:** Rules are free, instant, deterministic, and easy to verify with unit tests (e.g., the 4 CGPA assertions in `tests/test_extract.py`). On Day 3 the model mistakenly copied homepage URLs (`mindseekers.live`) into `apply_link`.

**What it cost:** Edge cases like relative dates (`"by Friday"`) or shortened links without `http://` aren't matched by simple regex.

**Would I do it again?** Yes—separating deterministic fields from model fields eliminated the easiest hallucinations.

---

## Open questions

| Question | Who settles it | Revisit if |
|---|---|---|
| Should multi-role brochures (`input_4.txt`, `input_5.txt`) output 1 record per role or 1 record with a `roles` array? | Placement Coordinator (project owner) | Owner requests per-role rows for tracking |
| How to represent degree-tiered CTC (`input_2.txt`: ₹8.0 LPA vs ₹5.5 LPA)? | Placement Coordinator (project owner) | More notices include degree-based pay tiers |
| Should records missing `deadline_date` or `apply_link` stay in outputs with `null` + flags? | Placement Coordinator (project owner) | Downstream dashboard requires non-null deadlines |

## Read-back (day 27)

1. *(To be filled by a cohort member on Day 27.)*

## Closing page (day 30)

**BUILT:** *(To be filled on Day 30 with `evals/score.py` numbers.)*

**GOT WRONG:** *(To be filled on Day 30.)*

**NEXT WITH A WEEK:** *(To be filled on Day 30.)*

**STILL OPEN:** *(To be filled on Day 30.)*

**One change to this plan:** *(To be filled on Day 30.)*

---

## AI draft → my changes

- **Drafted with:** Gemini, to fit my existing `docs/design.md`, `docs/findings.md`, and Day 14 rule-vs-model choices into the official `docs/decisions.md` template.
- **What I changed, and why:**
  - Mapped every field from my actual 13-field schema (plus `cgpa`) instead of generic placeholder fields.
  - Tied the "rule for URLs" decision directly to the Day 3 `mindseekers.live` `apply_link` mistake in `docs/findings.md` and the 4 CGPA assertions in `tests/test_extract.py`.
- **What the AI got wrong or missed here:** Initially gave me a simplified single-table `docs/decisions.md` instead of this full template with the decision blocks, open questions, and Day 27/30 placeholders.
- **The one line in this file I would defend hardest:** Sending deterministic fields (`cgpa`, URLs, flags) to a rule instead of the model is cheaper, testable, and avoids invented links.


# Architectural & Engineering Decisions

## Top 3 Decisions

### 1. Restrict retries strictly to timeouts and HTTP `429` (max 3 tries)
- **Chose:** Retry only timeouts and `429` using `retry-after` or exponential backoff + jitter, capped at 3 tries; let unexpected errors raise immediately.
- **Rejected & why:** Broad `except Exception` fallback returning empty JSON (from the patch-check PR). Rejected because it silently swallowed `503` spikes and real Python bugs, risking empty rows in the coordinator's sheet.
- **Revisit if:** Live `503 UNAVAILABLE` spikes begin breaking scheduled batch runs more than once a week.

### 2. Validate inputs before checking `GEMINI_API_KEY`
- **Chose:** Check for empty/whitespace, binary/control-character files, and `> 100,000` char length before checking for `GEMINI_API_KEY` or calling Gemini.
- **Rejected & why:** Checking the API key first. Rejected because garbage inputs like `data/dirty/garbage_image.txt` returned `api_key_missing` instead of `invalid_input` when run without a key.
- **Revisit if:** A new supported input format (like PDFs or images) is added to the pipeline.

### 3. Shorten `src/prompt.txt` and rely on `response_schema=NoticeExtraction`
- **Chose:** Remove the redundant JSON example and repeated field list from `src/prompt.txt` to cut input tokens (`1328.4 → 1077.4`, −18.9%).
- **Rejected & why:** Context caching or routing to a smaller model for Day 24. Rejected for now because `gemini-3.5-flash-lite` is already cheap (`₹0.07875`/input) and shortening the prompt gave an immediate, zero-infrastructure measurement.
- **Revisit if:** Monthly volume crosses 100,000 inputs or `avg_out` keeps creeping upward (since output tokens cost ~8.3× more than input tokens).

## Reversals
- **Day 9 spec → Day 23 implementation (retries):** Day 9 spec retried `500`/`503` errors as well as `429` and timeouts. Reversed to retry *only* timeouts and `429` so server errors and bugs surface loudly.
- **Day 9 spec → Day 22 implementation (truncated JSON):** Day 9 spec said to reject truncated JSON as `invalid_json`. Changed to retry once inside `validate_or_retry()`, then return partial output with `shape_invalid`.

## Open Questions
| Question | Owner | Status |
|---|---|---|
| Should transient `503 UNAVAILABLE` spikes get 1–2 limited retries inside `_call()`? | Monika Negi (Builder) | Open |
| Should `roles` exact-match scoring be added to `evals/score.py` and gated in CI? | Monika Negi (Builder) | Open |
| How should the coordinator flag wrong rows back after the first live weekly batch? | Placement Coordinator (Owner) | Open |

## Read-back
- **Reviewer:** Pending
- **3 choices in their own words:** Pending reply from cohort member.


