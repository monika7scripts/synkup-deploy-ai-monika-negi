# Week 4 Report — Extract Track

## Built
- Implemented `company_name_missing` flagging when `company_name` is empty in `src/extract.py` (Day 17).
- Added an 8-case eval set (`evals/cases.jsonl`), exact-match scorer (`evals/score.py`), pytest runner (`tests/test_extract.py`), and updated `docs/test-plan.md` with baseline scores: `company_name: 8/8`, `location: 7/8`, `ctc_min_lpa: 6/8`, `ctc_max_lpa: 6/8`, `stipend_monthly_inr: 8/8`, `deadline_date: 8/8`, `apply_link: 6/8` (Day 18).
- Completed a line-by-line self-trace of `src/extract.py` (lines 43–73) in `docs/findings.md` to document data flow and flag logic (Day 19).
- Reviewed and closed the `patch-check` PR (broad `try/except` swallowing errors), logged it in `FOUND.md`, and added `test_extract_notice_does_not_swallow_unexpected_errors` (Day 20).
- Added regression test `test_regression_missing_company_name_is_flagged`, verified it against the disabled/restored `company_name_missing` check, finalized `FOUND.md`, and re-verified `python -m pytest` (`11 passed, 2 xfailed, 1 xpassed`) and `python -m evals.score` with no regressions (Day 21).

## Broke
- On the `patch-check` PR, a broad `except Exception` swallowed both transient `503 UNAVAILABLE` API errors and real Python exceptions (`RuntimeError`), silently returning an empty `NoticeExtraction(flags=["api_error"])`.
- The first version of `test_extract_notice_does_not_swallow_unexpected_errors` mocked `validate_or_retry`, but Python evaluated `_call()` first and hit the live API with `"fake-key"`, throwing `400 INVALID_ARGUMENT`.
- Running `python -m pytest` and `python -m evals.score` without `GEMINI_API_KEY` set in PowerShell returned early with `api_key_missing` (dropping `company_name` to `1/8` and `location` to `2/8`).

## Fixed
1. Closed the `patch-check` PR without merging and mocked `google.genai.Client` in `test_extract_notice_does_not_swallow_unexpected_errors` so unexpected errors raise cleanly without hitting the live API.
2. Restored the `company_name_missing` check in `src/extract.py`, set `GEMINI_API_KEY` in the PowerShell session, and confirmed full green runs (`11 passed, 2 xfailed, 1 xpassed`) with no eval score regressions.

## Next
- Add explicit retry/backoff for transient `503 UNAVAILABLE` errors inside `_call()`.
- Expand failure-path tests (`tests/test_failures.py`) and complete the remaining `FOUND.md` / `docs/test-plan.md` gaps.
