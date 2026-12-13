# SPEC: what this tool does

> **Use AI, and use your brain.** You can draft this file with an AI tool. The file counts only if it is about your data, your owner and your choices.
>
> - Point every claim to evidence in your repo: a file, a test, a number you measured, or your owner's own words.
> - Be ready to explain any line without notes. The reviewers pick lines and ask you why.
> - Fill in the box at the end. Say what the AI drafted, what you changed, and what the AI got wrong.
>
> A rough page that is clearly yours scores higher than a polished, generic page.

> You write this file on days 6 to 10. A spec that reads well has not passed the test yet. The spec passes when another person builds from it without asking you a question. Hand it to someone before you call it done. Write down who you gave it to.

**Spec handed to:** Cohort peer (via synKup cohort thread) · **Questions they had to ask:** OPEN (awaiting peer reply on Day 6 opening post)

Every question they ask shows a hole in the spec. Fix the hole and hand the spec over again.

## Who it is for, and the problem (day 6)

This tool is for a college Placement Coordinator who receives messy placement drive notices and multi-page company brochures in mixed PDF formats and needs a clean, filterable table of job details (company name, job roles, location, CTC/stipend, application deadline, and apply link) with missing fields clearly flagged for review. The tool extracts and standardizes the fields present in each notice into structured JSON, and it will not decide student eligibility, rank companies, or guess missing deadlines and application links.

## What goes in

- **Formats:** Plain-text placement notices extracted from PDFs (`.txt` files in `01-inputs/`, 1 to 26 pages / 25 to 558 lines per file).
- **Fields present in raw text:** Company name, job role title(s), work location(s), CTC and/or internship stipend, and occasional HR contact emails or company website footers.
- **Volumes:** 5 real sample notices in Week 1; designed for batches of 10–50 placement notices per campus drive cycle.
- **What can be missing or wrong:**
  - `deadline_date` is absent in 5 of 5 sample notices.
  - Direct `apply_link` URLs are absent in 5 of 5 sample notices; 4 of 5 contain only general company website footers (`www.chicmicstudios.in`, `mindseekers.live`, `www.relinns.com`, `https://www.besanttechnologies.com/`).
  - `ctc_raw` is completely absent in `01-inputs/input_3.txt` and split into degree tiers in `01-inputs/input_2.txt`.
  - `location` is omitted in `01-inputs/input_4.txt` (despite requiring in-office work on line 301) and repeated twice inside a pipe-delimited table in `01-inputs/input_2.txt`.
  - Multi-role proposals (`01-inputs/input_4.txt`, `01-inputs/input_5.txt`) bundle 9 separate roles into a single PDF.

## What comes out (day 6)

For each input notice file, the tool outputs one UTF-8 JSON object matching the schema below:

```json
{
  "source_file": "string (relative path to input file)",
  "company_name": "string | null",
  "roles": ["string"],
  "location": "string | null",
  "ctc_raw": "string | null",
  "ctc_min_lpa": "number | null",
  "ctc_max_lpa": "number | null",
  "stipend_raw": "string | null",
  "stipend_monthly_inr": "number | null",
  "deadline_date": "string (YYYY-MM-DD) | null",
  "apply_link": "string (URL) | null",
  "company_website": "string | null",
  "flags": ["string"]
}
```
- **Roles normalization:** Multiple or comma-separated roles in a single notice (such as `"QA, HTML"` in `01-inputs/input_1.txt`) are split into separate strings inside the single notice's `roles` array (`["QA", "HTML"]`) rather than creating separate JSON objects.


## What it must do (day 7)

1. **Missing salary stays empty and gets flagged (Extract track requirement):**
   - **Rule:** When an input notice contains neither a CTC figure nor an internship stipend (such as `01-inputs/input_3.txt`), the output sets `ctc_raw: null`, `ctc_min_lpa: null`, `ctc_max_lpa: null`, `stipend_raw: null`, `stipend_monthly_inr: null`, and appends `"salary_missing"` to `flags`.
   - **Proves it false:** An input notice with no salary statement (`input_3.txt`) where the tool invents a non-null `ctc_min_lpa` or omits `"salary_missing"` from `flags`.

2. **Homepage footers are not treated as application links:**
   - **Rule:** When an input notice contains only a company homepage URL (such as `mindseekers.live` in `01-inputs/input_2.txt` or `www.chicmicstudios.in` in `01-inputs/input_1.txt`) and no dedicated registration form or job portal URL, the output sets `apply_link: null`, places the homepage in `company_website`, and appends `"apply_link_missing"` to `flags`.
   - **Proves it false:** `01-inputs/input_2.txt` returning `"apply_link": "mindseekers.live"` or omitting `"apply_link_missing"` from `flags`.

3. **Tabular location extraction without duplication:**
   - **Rule:** When a notice lists the same work city across multiple rows of a pipe-delimited table (such as `SALES | INSIDE SALES | NOIDA` and `MARKETING | LEADS GENERATION | NOIDA` in `01-inputs/input_2.txt`), the output sets `location: "NOIDA"` (non-null, deduplicated) rather than `null` or `"NOIDA, NOIDA"`.
   - **Proves it false:** `01-inputs/input_2.txt` returning `location: null` (the `v0` omission bug) or repeating `"NOIDA"` twice.

4. **Missing application deadline stays `null` and gets flagged:**
   - **Rule:** When an input notice specifies no application closing date (all 5 files in `01-inputs/`), the output sets `deadline_date: null` and appends `"deadline_missing"` to `flags`.
   - **Proves it false:** Any input in `01-inputs/input_1.txt` through `input_5.txt` returning a fabricated `YYYY-MM-DD` string in `deadline_date` or omitting `"deadline_missing"` from `flags`.

## Boundaries (day 8)

### In scope

- Extract core placement fields (`company_name`, `roles`, `location`, `ctc_raw`, `ctc_min_lpa`, `ctc_max_lpa`, `stipend_raw`, `stipend_monthly_inr`, `deadline_date`, `apply_link`, `company_website`, `min_cgpa`, and `flags`) from plain-text placement notices in `01-inputs/` into UTF-8 JSON.
- Deduplicate repeated tabular values (such as `"NOIDA"` appearing across multiple rows in `01-inputs/input_2.txt`) and separate general company homepages (`mindseekers.live`) from direct application links.
- Emit explicit missing-data flags (`salary_missing`, `deadline_missing`, `apply_link_missing`) whenever a field is absent rather than guessing values.

### Out of scope

- **OCR on scanned or image-only PDFs:** Reason: `01-inputs/` already supplies extracted text files, and adding OCR libraries adds latency and installation fragility before core extraction works. Revisit if: the Placement Coordinator provides image-only scans with zero embedded text.
- **Automated student eligibility filtering or shortlisting:** Reason: Eligibility depends on live student CGPA sheets, backlog rules, and department policies outside the placement notice text. Revisit if: the Placement Coordinator connects a verified student roster database in a future release.
- **Splitting 9-role company brochures into separate per-role JSON objects *(Moved from In Scope for Day 8 — a 3-minute demo does not need multi-record splitting)*:** Reason: Brochures like `01-inputs/input_4.txt` and `01-inputs/input_5.txt` bundle 9 roles across 375–558 lines; keeping one JSON object per notice with a `roles` array keeps schema validation predictable for `v1.0`. Revisit if: the Placement Coordinator explicitly requests one row per role in CSV exports.
- **Tempted by, not built — Company reputation & Glassdoor/ambitionBox salary enrichment:** Reason: Fetching external reviews or estimating missing salaries violates our core rule against inventing data absent from the notice. Revisit if: the Placement Coordinator asks for a separate market-benchmarking tool.

### Provisional

- **Degree-tiered CTC representation (`ctc_min_lpa` and `ctc_max_lpa` floats alongside `ctc_raw`):** Currently stored as min/max floats (`5.5` and `8.0` for `01-inputs/input_2.txt`) with `"TIERED_CTC"` in `flags`; may switch to a degree-keyed dictionary if the Placement Coordinator needs per-degree filtering.
- **Minimum CGPA / percentage cutoff extraction (`min_cgpa`):** Reported verbatim as a numeric/raw requirement when stated in the notice, pending confirmation on how mixed CGPA vs. 10th/12th percentage cutoffs should be formatted.

### The decision this tool does not make

- **Student eligibility and shortlisting:** The tool reports the stated CGPA or degree criteria from the notice; it **does not decide who is eligible** to apply or shortlist students. The **Placement Coordinator** makes all eligibility and shortlisting decisions.

## Failure behaviour (day 9)

| Trigger | Response (reject, partial with a flag, or retry) | What the caller sees | Flag |
|---|---|---|---|
| Input file is empty, unreadable, or not a valid `.txt` notice | Reject | Error message (`"invalid_input: empty or non-text file"`) and no JSON record emitted | `invalid_input` |
| A field does not parse cleanly (e.g., tiered CTC or missing deadline/apply link) | Partial with a flag | Valid JSON object with the unparsed field set to `null` (or raw text preserved in `ctc_raw`) and the remaining fields populated | `parse_partial` (plus specific field flags like `salary_missing`, `deadline_missing`, `apply_link_missing`) |
| Gemini API is down (`500` / `503` / network timeout) | Retry (up to 2 exponential-backoff retries), then reject | Warning logged during retries; if still down, exits with error `"api_unavailable"` and skips writing partial output | `api_unavailable` |
| Gemini API returns `429` (too many requests / rate limit) | Retry (wait 5s → 15s, up to 2 retries), then reject | Rate-limit wait message in terminal; if still throttled, exits with `"rate_limited"` | `rate_limited` |
| Model returns invalid or truncated JSON | Retry once with strict JSON-only reminder; if still invalid, reject | Error logged with raw response snippet; no corrupt JSON written | `invalid_json` |
| Input notice exceeds model context limit | Reject | Error message (`"context_limit_exceeded: split notice before extraction"`) and file skipped | `context_limit_exceeded` |

## Model plan (day 9)

| Item | My plan |
|---|---|
| Model | `gemini-3.5-flash-lite` (verified working in `scripts/extract_v0.py` after `gemini-1.5-flash` returned `404 NOT_FOUND`) |
| Tokens and ₹ per input | ~400–3,500 input tokens + ~150–250 output tokens per notice (measured in `outputs/v0_raw.json`); ~₹0.004 to ₹0.03 per notice |
| What I can cache | The system prompt and JSON output schema instructions across all notices in a batch run |
| What a rule or a cheaper model can handle | Deterministic Python regex/rules handle URL classification (`company_website` vs. `apply_link`), deduplicating repeated cities (`NOIDA`), `YYYY-MM-DD` date checks, and setting `*_missing` flags without an LLM call |
| Cost cap per run | ₹5.00 maximum per batch run (hard stop if cumulative token cost exceeds ₹5.00 or 50 notices per run) |


## AI draft → my changes

- **Drafted with:** Gemini (used to structure the Day 6 spec opening/schema, Day 7 testable rules, and Day 8 boundary lists from `01-inputs/` and `docs/findings.md`).
- **What I changed, and why:**
  - Separated `company_website` from `apply_link` in both golden files (`evals/golden/`) so `mindseekers.live` and `www.chicmicstudios.in` are stored as `company_website` while `apply_link` stays `null` with `apply_link_missing`, fixing the overconfidence bug observed in `outputs/v0_raw.json`.
  - Moved multi-role brochure splitting (`01-inputs/input_4.txt`, `01-inputs/input_5.txt`) from `In scope` to `Out of scope` on Day 8 so the 3-minute demo stays focused on reliable single-notice JSON extraction without schema ambiguity.
  - Added the explicit Extract-track boundary under `The decision this tool does not make` stating that the tool reports stated CGPA criteria while the Placement Coordinator decides who is eligible.
- **What the AI got wrong or missed here:** Initially kept multi-role brochure splitting inside `In scope`, which would have complicated `v1.0` schema tests before the 3-minute demo, and omitted `ctc_raw`/`stipend_raw` alongside numeric fields.
- **The one line in this file I would defend hardest:** `The tool reports the stated CGPA or degree criteria from the notice; it does not decide who is eligible to apply or shortlist students. The Placement Coordinator makes all eligibility and shortlisting decisions.`