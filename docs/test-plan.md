# TEST PLAN: what you test, how, and what "pass" means

> **Use AI, and use your brain.** You can draft this file with an AI tool. The file counts only if it is about your data, your owner and your choices.
>
> - Point every claim to evidence in your repo: a file, a test, a number you measured, or your owner's own words.
> - Be ready to explain any line without notes. The reviewers pick lines and ask you why.
> - Fill in the box at the end. Say what the AI drafted, what you changed, and what the AI got wrong.
>
> A rough page that is clearly yours scores higher than a polished, generic page.

> Start this file on day 7 from the requirements in your spec. Extend it on days 18 and 25. A reviewer reads this file first. Then the reviewer runs `pytest` and `python evals/score.py`. The results must match this page exactly.

**Runs on:** every push, through GitHub Actions (to be configured on Day 16). `pytest` must be green (with expected `xfail` markers until Day 11). · **Last full run:** 2026-12-13, local `pytest` (`1 passed, 3 xfailed`).

## 1. What you test at each level

| Level | What it proves | Where | How many | Who runs it |
|---|---|---|---|---|
| Requirement tests | Each "must" in the spec holds. | `tests/test_spec.py` | 3 (`xfail` on Day 7) | CI runs them. |
| Unit tests | Each component does its one job. | `tests/test_basic.py` | 1 (expanding Day 11) | CI runs them. |
| Shape tests | Invalid model output never gets through. | `tests/` | 0 (planned Day 13) | CI runs them. |
| Evals | The output is right this often, per field. | `evals/cases.jsonl`, `evals/score.py` | 2 golden files now; 8 cases on Day 18 | You run them by hand before a release. |
| Failure tests | Every row of the spec's failure table behaves as written. | `tests/test_failures.py` | 0 (planned Day 22) | CI runs them. |
| Regression tests | A bug you fixed stays fixed. | `tests/` | 0 (planned Day 17) | CI runs them. |

## 2. Requirement → test

Every numbered "must" and "must not" in `docs/spec.md` has a test. A requirement with no test is not done.

| Spec line | Test name | Status (xfail or pass) |
|---|---|---|
| Rule 1 (`docs/spec.md`): Missing salary sets CTC/stipend fields to `null` and appends `"salary_missing"` to `flags` (`01-inputs/input_3.txt`). | `tests/test_spec.py::test_missing_salary_returns_null_and_flag` | `xfail` |
| Rule 2 (`docs/spec.md`): General company homepage footers (`mindseekers.live`) are stored in `company_website` while `apply_link` stays `null` with `"apply_link_missing"` (`01-inputs/input_2.txt`). | `tests/test_spec.py::test_homepage_footer_not_used_as_apply_link` | `xfail` |
| Rule 3 (`docs/spec.md`): Repeated tabular locations (`NOIDA` twice in `01-inputs/input_2.txt`) extract as single deduplicated `"NOIDA"`. | `tests/test_spec.py::test_tabular_location_extracted_and_deduplicated` | `xfail` |
| Rule 4 (`docs/spec.md`): Absent application deadlines (`01-inputs/input_1.txt`–`input_5.txt`) set `deadline_date: null` and append `"deadline_missing"` to `flags`. | Planned (Day 11 alongside `src/extract.py`) | Planned |

## 3. Eval set

1. **How many cases:** 2 hand-worked golden cases on Day 6 (`evals/golden/ordinary_chicmic.json` and `evals/golden/awkward_mindseekers.json`), expanding to 8 cases in `evals/cases.jsonl` on Day 18.
2. **How they were chosen:**
   - **Normal:** `01-inputs/input_1.txt` (ChicMic Studios) — single company, clear city (`Mohali`), standard stipend (`10K per month`) + CTC range (`2.64 - 3.6 LPA`).
   - **Edge / Awkward:** `01-inputs/input_2.txt` (Mindseekers) — degree-tiered CTC (`₹8.0 LPA` vs. `₹5.5 LPA`), repeated table location (`NOIDA`), and bare website footer (`mindseekers.live`) that caused an overconfident `apply_link` mistake in `outputs/v0_raw.json`.
   - **Failure / Multi-role (to add Day 18):** `01-inputs/input_3.txt` (missing CTC and tagline-only company name) plus `01-inputs/input_4.txt` and `01-inputs/input_5.txt` (9-role brochures).
3. **Who wrote the expected values:** Written by hand by Monika Negi directly from the line-numbered text in `01-inputs/`, never copied from `outputs/v0_raw.json`.
4. **What is not tested yet:** Scanned/image-only PDFs without embedded text, non-English notices, and automated scoring via `evals/score.py` (scheduled for Day 18).

## 4. Pass criteria for release

- All CI tests in `tests/` are green (`0 failed`, `0 xfailed` by Day 11+).
- Per-field exact match is at least 80% across the 8-case eval set (`evals/score.py` on Day 18).
- No field scores below the previous release.
- The tool invents zero values (`deadline_date`, `apply_link`, `ctc_min_lpa`) on missing-field notices and `data/dirty/` inputs.

## 5. Known gaps

- `src/extract.py` does not exist yet (scheduled for Day 11), so all 3 tests in `tests/test_spec.py` are marked `@pytest.mark.xfail` on Day 7 as required by the plan.
- GitHub Actions CI workflow (`.github/workflows/`) is not active yet (scheduled for Day 16); tests are currently run locally via `pytest`.
- Failure-path tests (`tests/test_failures.py`) and 6+ broken inputs (`data/dirty/`) are not built yet (scheduled for Days 12 and 22).

---

## AI draft → my changes

- **Drafted with:** Gemini (used to align the Day 7 requirement-to-test mapping with the official synKup `test-plan.md` template).
- **What I changed, and why:**
  - Linked all 3 Day 7 `xfail` tests in `tests/test_spec.py` directly to my measured `v0` audit failures (`01-inputs/input_2.txt` homepage footer and `NOIDA` table omission) and the Extract track `salary_missing` rule (`01-inputs/input_3.txt`).
  - Added honest current counts (`3 xfail`, `1 unit`, `2 golden files`) in Section 1 and explicitly noted under Section 5 that `src/extract.py` and GitHub Actions are scheduled for Days 11 and 16.
- **What the AI got wrong or missed here:** Initially used a simplified table instead of the official 5-section template (`What you test at each level`, `Requirement → test`, `Eval set`, `Pass criteria for release`, `Known gaps`).
- **The one line in this file I would defend hardest:** `The tool invents zero values (deadline_date, apply_link, ctc_min_lpa) on missing-field notices and data/dirty/ inputs.`