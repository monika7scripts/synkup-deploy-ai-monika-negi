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
