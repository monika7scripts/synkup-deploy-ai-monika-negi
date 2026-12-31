# Findings: monika7scripts

> **Use AI, and use your brain.** You can draft this file with an AI tool. The file counts only if it is about your data, your owner and your choices.
>
> - Point every claim to evidence in your repo: a file, a test, a number you measured, or your owner's own words.
> - Be ready to explain any line without notes. The reviewers pick lines and ask you why.
> - Fill in the box at the end. Say what the AI drafted, what you changed, and what the AI got wrong.
>
> A rough page that is clearly yours scores higher than a polished, generic page.

> Look at the data before you design anything. The data shows you which fields exist. If you guess, you invent fields that are not there.
>
> You add to this file on many days. Each section names its day.

## What I was given (day 2)

- **Count:** 5 real campus placement drive notices and recruitment proposals (`01-inputs/input_1.txt` through `01-inputs/input_5.txt`), with unedited originals stored in ignored `data/private/`.
- **Formats:** Plain text extracted from 1-page to 26-page placement PDFs, spanning short single-company notices (`input_1.txt`–`input_3.txt`), tabular role matrices (`input_2.txt`), and multi-role brochures (`input_4.txt`, `input_5.txt`).
- **Source:** Collected from the college Placement Coordinator (project owner).

## Observed, assumed, question (day 2)

Read one input from start to end (`01-inputs/input_1.txt`, ChicMic Studios JD):

- **Observed:** Company name is ChicMic Studios, location is Mohali, job title is `"QA, HTML"`, and CTC is `"2.64 - 3.6 LPA"` with a `"10K per month"` internship stipend.
- **Observed:** There is no application deadline date anywhere in the document, and the only URL is a general homepage footer (`www.chicmicstudios.in`).
- **Observed:** Longer notices (`input_4.txt` at 558 lines and `input_5.txt` at 375 lines) bundle 9 distinct job roles into a single document rather than 1 role per file.
- **Assumed:** When a notice omits an application deadline, the placement cell shares the deadline separately in a student message rather than inside the JD PDF.
- **Assumed:** Multi-role brochures will likely need to emit one JSON record per role or store an array of roles once the owner confirms.
- **Question:** For notices with multiple roles and different CTC tiers (such as Mindseekers in `input_2.txt` offering `₹8.0 LPA` for Engineering/MBA/MCA and `₹5.5 LPA` for BBA/BCA), how should the extractor represent the CTC field?

## Field table (day 2)

Cover 3 inputs. Use 6 rows or fewer. Write each field name as it appears, with its spelling.

| Field | Input 1 (`input_1.txt`) | Input 2 (`input_2.txt`) | Input 3 (`input_3.txt`) |
|---|---|---|---|
| company_name | filled (`ChicMic Studios`) | filled (`Mindseekers`) | filled (`Grazitti`) |
| job_title | filled (`QA, HTML`) | filled (`Business Development Executive / Pre-Sales Executive`) | filled (`Associate Analyst – Cyber Security`) |
| location | filled (`Mohali`) | filled (`NOIDA`) | filled (`Panchkula, Haryana`) |
| ctc | filled (`2.64 - 3.6 LPA`) | filled (`₹8.0 LPA` / `₹5.5 LPA`) | missing |
| stipend | filled (`10K per month`) | missing | missing |
| deadline | missing | missing | missing |

## Model mistakes (day 3)

Label each wrong field as invention, omission, overconfidence or format drift.

| Field | What the model returned | Source line | Label |
|---|---|---|---|
| `apply_link` (`input_2.txt`) | `"mindseekers.live"` | Footer URL line (`mindseekers.live`) — general company website, not an application form | overconfidence |
| `location` (`input_2.txt`) | `null` | Table rows `SALES \| INSIDE SALES \| NOIDA` and `MARKETING \| LEADS GENERATION \| NOIDA` | omission |
| `company_name` (`input_3.txt`) | `null` | Line 1 (`Grazitti Creating Intelligent Experiences`) | omission |

## What makes these inputs hard

List the specific things that would break a simple parser. Be concrete. "Three of the five have no date column" is better than "inconsistent formatting".

- All 5 inputs have no application deadline date (`deadline_date` is absent in 5 of 5 files).
- Four of the 5 inputs include only a bare company homepage URL or HR email rather than a direct application form link (`apply_link` is absent in 5 of 5 files).
- Two of the 5 inputs (`input_4.txt` at 558 lines, `input_5.txt` at 375 lines) bundle 9 separate job roles into one PDF instead of 1 role per notice.
- Three of the 5 inputs format compensation differently: stipend + CTC range (`input_1.txt`), degree-tiered LPA (`input_2.txt`), or per-role salary ranges (`input_5.txt`), while `input_3.txt` omits CTC completely.
- `input_4.txt` requires `"full time (in-office) Employment"` (line 301) without stating the office city anywhere in the 558 lines.
- `input_5.txt` is a training/placement partner proposal (`2500+ Hiring Partners`, lines 16–18) rather than a single direct employer, and contains PDF extraction artifacts (`1b Besant Technologies` on line 24).

## Open questions (day 5)

Ordered with the question that changes the design most first:

| Question | QUESTION or ASSUMING | Who settles it |
|---|---|---|
| 1. **Multi-role notices (`input_4.txt`, `input_5.txt`):** Should one multi-role PDF output 1 JSON record per role (9 records) or 1 JSON record per notice with a `roles` array? *(Changes core output schema and evaluation counts most.)* | QUESTION | Placement Coordinator (project owner; cohort stand-in consulted on Day 5 while awaiting owner reply) |
| 2. **Degree-tiered and range CTC (`input_1.txt`, `input_2.txt`, `input_5.txt`):** Going forward assuming we store `ctc_raw` plus nullable numeric `ctc_min_lpa` and `ctc_max_lpa` floats rather than separate degree-tier fields until told otherwise. | ASSUMING | Placement Coordinator (project owner) |
| 3. **Missing deadlines and homepage-only URLs (`input_1.txt`–`input_5.txt`):** Going forward assuming we retain records missing `deadline_date` or `apply_link` with `null` values (never treating bare company homepages as `apply_link`) and flag them for review. | ASSUMING | Placement Coordinator (project owner) |

## Dirty-data runs (day 12)

Ran `src/extract.py::extract_notice()` on 6 messy variants in `data/dirty/`. Nothing was fixed yet.
| Input file | What I got | Label |
|---|---|---|
| `data/dirty/01_removed_field.txt` | `apply_link: null`, `flags: ["apply_link_missing"]`; all model fields `null`/`[]` | `missing_field_stubbed` |
| `data/dirty/02_empty_field.txt` | `apply_link: null`, `flags: ["apply_link_missing"]`; no `salary_missing` or `deadline_missing` flag yet | `empty_field_not_flagged` |
| `data/dirty/03_unit_changed.txt` | `apply_link` extracted; `ctc_raw`, `ctc_min_lpa`, `ctc_max_lpa` are `null` for `Rs 6,00,000 p.a.` | `unit_not_parsed` |
| `data/dirty/04_broken_line.txt` | `apply_link` extracted; `company_name`, `roles`, `location`, `ctc_*` are `null`/`[]` due to mid-value line breaks | `multiline_value_dropped` |
| `data/dirty/05_two_roles.txt` | `apply_link` extracted; `roles: []`, split CTC (`6 LPA / 4.5 LPA`) returned `null` | `multi_role_not_extracted` |
| `data/dirty/06_hinglish_line.txt` | `apply_link` extracted; Hinglish note ignored; model fields `null`/`[]` | `hinglish_unparsed` |

## Prompt check: before & after (day 13)

- **Line changed in `src/prompt.txt`:** Added `"return null when absent, never guess"` and `"Never copy a company homepage footer URL into apply_link."`
- **Before (3 inputs):** Model copied homepage URLs / guessed missing values where absent.
- **After (3 inputs):** Returned `null` for absent `deadline_date`, `apply_link`, and missing `ctc_*`, with explicit flags in `flags`.
- **Shape validation:** Added `NoticeExtraction` (Pydantic `model_validate_json`) with 1 retry and `shape_invalid` fallback (`tests/test_extract.py`).


## Same input, five runs (day 15)

Ran `extract_notice()` 5 times on `01-inputs/input_1.txt` (with `temperature=0.0`, no cache):

| Field | Stable? | Note |
|---|---|---|
| `source_file` | Stable (5/5) | Always exact filename passed by caller (rule) |
| `company_name` | Stable (5/5) | Rule/prompt locks it cleanly to `"ChicMic Studios"` |
| `roles` | Can vary | List order/phrasing can shift across model runs; test with property check (`len >= 1`, item type is `str`) |
| `deadline_date` | Stable (5/5) | Regex rule; always `null` when absent |
| `apply_link` | Stable (5/5) | Regex rule; never copies homepage footer URLs |
| `flags` | Stable (5/5) | Rule-based check; order can vary if multiple flags exist, so test with `in` |


## Day 19 — Code Trace (Self-Trace: `src/extract.py`)

- **File traced:** `src/extract.py` (self-trace — skipped peer `exercises/other.py` and GitHub issue)
- **Signature & return value:** `def extract_notice(text: str, source_file: str = "input.txt", model_name: str = "gemini-3.5-flash-lite") -> dict[str, Any]`
- **Input traced:** `01-inputs/input_3.txt`

| Line | Variable | Value |
|---|---|---|
| 43 | `source_file` | `"01-inputs/input_3.txt"` |
| 45 | `api_key` | `<loaded from GEMINI_API_KEY env var, redacted>` |
| 52 | `prompt_template` | `<contents of src/prompt.txt>` |
| 53 | `client` | `genai.Client(api_key=api_key)` |
| 56 | `contents` | `f"{prompt_template}\n\nSource file: 01-inputs/input_3.txt\nNotice:\n{text}"` |
| 59–67 | `resp` | Gemini `generate_content` response (`application/json`, `NoticeExtraction`, `temperature=0.0`) |
| 68 | `resp.text` | Raw JSON string returned by Gemini (or `""` if empty) |
| 70 | `result` | `dict` from `validate_or_retry(...)`: `company_name: None`, `roles: ['Associate Analyst – Cyber Security']`, `flags: ['salary_missing', 'deadline_missing', 'apply_link_missing']` |
| 71–72 | `result["flags"]` | Appends `'company_name_missing'` since `company_name` is `None` |
| 73 | `return result` | Final validated `dict` with all 4 missing-field flags |

**Three sentences:**
1. **What the code does:** `extract_notice()` loads `src/prompt.txt`, sends the notice to Gemini with structured JSON output (`NoticeExtraction`, `temperature=0.0`), validates/retries the reply via `validate_or_retry()`, and appends `company_name_missing` if `company_name` is empty.
2. **What I would change:** I would add retry/backoff logic for `503 UNAVAILABLE` server errors directly inside `_call()` so both `pytest` and `evals/score.py` don't fail during API demand spikes.
3. **What I do not understand:** I want to double-check how `validate_or_retry()` handles partial/malformed JSON when the retry call also fails—whether it preserves any already-parsed fields or resets them all to `None`.


## Cost (days 3, 14 and 24)

Pricing page date: 2026-12-13 (Gemini 3.5 Flash-Lite standard API pricing).

| Day | What I ran | Tokens in | Tokens out | Cached tokens | Cost per input (₹) | Time per input (s) |
|---|---|---|---|---|---|---|
| Day 3 | `scripts/extract_v0.py` on `input_1.txt`, `input_2.txt`, `input_3.txt` (3 inputs total: 2,149 in / 409 out, ₹0.048 total) | 716 (avg) | 136 (avg) | 0 | ₹0.016 (avg) | ~1.4s |
| Day 14 | `src/extract.py` on `01-inputs/input_1.txt` (2 runs, laptop, no cache, `api_key_missing` early return) | 0 (est. 716 from Day 3) | 0 (est. 136 from Day 3) | 0 | ₹0.00 local (est. ₹0.016 / ₹16 per 1,000 live) | 0.0015s / 0.0010s (read: ~0.001s, extract: ~0.0003s) |

---

## AI draft → my changes

- **Drafted with:** Gemini (used to organize my Day 2 notes, Day 3 `docs/v0_audit.md` error log, and Day 5 open questions into synKup's official `docs/findings.md` template).
- **What I changed, and why:**
  - Merged my original Day 2 notes and Day 5 ranked questions into the exact template section headings (`## What I was given (day 2)`, `## Model mistakes (day 3)`, `## Open questions (day 5)`, and `## Cost (days 3, 14 and 24)`) so reviewers and ARKA can locate every day's evidence immediately.
  - Added the concrete Day 3 token/cost metrics (`2,149` input tokens, `409` output tokens, `₹0.048` total across 3 inputs) and exact line citations from `input_4.txt` (line 301) and `input_5.txt` (lines 16–18, 24).
- **What the AI got wrong or missed here:** My earlier `docs/findings.md` skipped the Day 3 model mistakes table and cost table from the official template and used bullet lists instead of the required 3-column table for `## Open questions (day 5)`.
- **The one line in this file I would defend hardest:** `Going forward assuming we retain records missing deadline_date or apply_link with null values (never treating bare company homepages as apply_link) and flag them for review.`