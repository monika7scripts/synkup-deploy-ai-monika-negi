# FOUND: what the model got confidently wrong

## Finding 1

**Where:** `src/extract.py` (`extract_notice`) — missing-field flag logic

**What it claimed:** On `01-inputs/input_3.txt`, the output returned `'company_name': None` with `'flags': ['salary_missing', 'deadline_missing', 'apply_link_missing']` — omitting any flag for the missing company name.

**Why it looked right:** The schema returned valid JSON with three accurate missing-field flags, so at a glance it looked like every missing required field had been flagged for the placement coordinator.

**What was actually true:** `company_name` is a required field for a placement notice table; returning `None` without flagging it lets an incomplete row slip through silently.

**How I caught it:** Ran `extract_notice()` on 6 inputs (3 from `01-inputs/` and 3 from `data/dirty/`) on Day 17 and checked every field and flag against the source text.

**What I changed so it cannot happen again:** Added regression test `tests/test_extract.py::test_missing_company_name_is_flagged` asserting `"company_name_missing" in result["flags"]` when `company_name` is `None`.

---

## Finding 2

**Where:** `01-inputs/input_1.txt` (`src/prompt.txt` / `extract_notice`)

**What it claimed:** `'roles': ['QA', 'HTML']`

**Why it looked right:** Both are short, valid-looking strings inside the `roles` list and passed Pydantic list-of-strings validation.

**What was actually true:** Not promoted to a blocking bug yet—`evals/score.py` does not score `roles` exact strings, so it is tracked as a known gap in `docs/test-plan.md` rather than a failed release gate.

**How I caught it:** Same Day 17 field-by-field audit across 6 inputs.

**What I changed so it cannot happen again:** Documented the `roles` gap in `docs/test-plan.md` Section 3 and kept the regression suite focused on enforced schema/flag rules (`tests/test_extract.py::test_regression_missing_company_name_is_flagged`).

---

## Finding 3

**Where:** `src/extract.py` (`extract_notice`) — PR from branch `patch-check` (closed without merging)

**What it claimed:** Wrapping `validate_or_retry(_call(), ...)` in `except Exception: return NoticeExtraction(source_file=source_file, flags=["api_error"]).model_dump()` safely fixes crashes on `data/dirty/` and transient API failures.

**Why it looked right:** The function stopped crashing and always returned valid Pydantic JSON with a flag, making every run appear green.

**What was actually true:** The broad `except Exception` swallowed *all* failures—including transient `503 UNAVAILABLE` spikes and real code bugs (`RuntimeError`, `FileNotFoundError`, `KeyError`)—silently dropping notice data instead of retrying or surfacing the bug.

**How I caught it:** Reviewed the `patch-check` PR against the three tricks (caught Trick #1: catching an error and returning a default) and wrote a test expecting unexpected errors to raise.

**What I changed so it cannot happen again:** Closed the `patch-check` PR without merging and added `tests/test_extract.py::test_extract_notice_does_not_swallow_unexpected_errors`.


## AI draft → my changes

- **Drafted with:** Gemini to structure `FOUND.md` and identify the missing flag pattern in my live output.
- **What I changed, and why:**
  - Used my actual Day 17 live API outputs from `01-inputs/input_3.txt` and `01-inputs/input_1.txt` instead of generic examples.
  - Added a regression test checking the exact `'company_name_missing'` flag.
- **What the AI got wrong or missed here:** Initially flagged `api_key_missing` as an error before pointing out that `.env` wasn't loaded into PowerShell.
- **The one line in this file I would defend hardest:** Valid JSON with accurate-looking flags can still silently drop a required missing-field warning (`company_name_missing`).
