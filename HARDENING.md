# HARDENING: what the tool does with bad input

> **Use AI, and use your brain.** You can draft this file with an AI tool. The file counts only if it is about your data, your owner and your choices.
>
> - Point every claim to evidence in your repo: a file, a test, a number you measured, or your owner's own words.
> - Be ready to explain any line without notes. The reviewers pick lines and ask you why.
> - Fill in the box at the end. Say what the AI drafted, what you changed, and what the AI got wrong.
>
> A rough page that is clearly yours scores higher than a polished, generic page.

> You start this file on day 22 and close it on day 25. Real data is never clean. This file shows that you planned for that.

## What I fed it

| File | What is wrong with it |
|---|---|
| `data/dirty/01_removed_field.txt` | Key notice field removed from the input text |
| `[fill in other 5 files in data/dirty/]` | `[brief note on what is broken in each]` |
| `data/dirty/garbage_image.txt` | Fake PNG binary header bytes (`\x89PNG...`) renamed to `.txt` |
| `cutoff.txt` (inline in `tests/test_failures.py::test_truncated_model_reply_flagged`) | Truncated JSON model reply: `{"company_name": "Acme", "roles": ["SDE` |
| `empty.txt` (inline in `tests/test_failures.py::test_empty_input_rejected`) | Whitespace-only input (`"   "`) |

## What broke the first time

- Running `data/dirty/garbage_image.txt` first returned `flags: ['api_key_missing']` instead of rejecting it as `invalid_input`, because `extract_notice()` checked `GEMINI_API_KEY` before validating the input text.
- On the earlier `patch-check` PR, a broad `except Exception` swallowed both transient `503 UNAVAILABLE` errors and real `RuntimeError` bugs by returning an empty `NoticeExtraction(flags=["api_error"])`.
- The first version of `test_extract_notice_does_not_swallow_unexpected_errors` mocked `validate_or_retry`, but Python evaluated `_call()` first and hit the live Gemini API with `"fake-key"`, failing with `400 INVALID_ARGUMENT`.
- Running `python -m pytest` and `python -m evals.score` without `GEMINI_API_KEY` set in PowerShell caused early `api_key_missing` exits, dropping `company_name` from `8/8` to `1/8` and `location` from `7/8` to `2/8`.

## Failure paths

| Failure path | What the tool does (reject, partial with a flag, or retry) | Message the user sees | Test | Where reality differed from the spec |
|---|---|---|---|---|
| Empty / blank notice | Reject (`invalid_input`) | This notice file is empty. Please upload a readable text notice and try again. | `tests/test_failures.py::test_empty_input_rejected` | Moved validation above the API key check so blank files reject before calling Gemini. |
| Garbage / binary file (image renamed to `.txt`) | Reject (`invalid_input`) | We could not read this file as text. Please upload a plain `.txt` placement notice. | `tests/test_failures.py::test_garbage_binary_file_rejected` | Previously returned `api_key_missing` when no key was set; now caught by null/control-char check. |
| Missing `company_name` (`01-inputs/input_3.txt`) | Partial with a flag (`company_name_missing`) | Extracted partial notice details. Company name is missing; please verify before publishing. | `tests/test_extract.py::test_regression_missing_company_name_is_flagged` | Model returned `None` with no explicit flag until lines 71–72 were added in `src/extract.py`. |
| Cut-off / truncated model JSON reply | Partial with a flag (`shape_invalid`) | The extracted output was incomplete. Please review this notice manually and re-run if needed. | `tests/test_failures.py::test_truncated_model_reply_flagged` | Day 9 spec said reject (`invalid_json`), but `validate_or_retry()` retries once then returns `shape_invalid`. |
| Timeout or HTTP `429` rate limit | Retry (max 3 tries, `retry-after` or backoff + jitter) | The service is temporarily busy. Retrying automatically—please wait a moment. | `tests/test_failures.py::test_forced_timeout_retries_3_tries_and_logs`, `tests/test_failures.py::test_forced_429_standin_uses_retry_after_and_stops_at_3` | Day 9 spec also retried `500`/`503`; narrowed retries strictly to timeouts and `429`, stopping after 3 tries. |
| Non-retryable API/code error (`400`, `RuntimeError`) | Reject (raise) | Could not process this notice right now. Check the input and configuration, then try again. | `tests/test_failures.py::test_non_retryable_error_raises_immediately` | Broad `except` blocks risked hiding bugs; now unexpected errors raise immediately. |
| Input exceeds context limit (`> 100,000` chars) | Reject (`context_limit_exceeded`) | This notice is too long to process. Please split it into smaller files and retry. | `tests/test_failures.py::test_forced_context_limit_exceeded_rejected` | Added a hard character limit check before the API call. |
| Missing `GEMINI_API_KEY` | Reject (`api_key_missing`) | Extraction is not configured right now. Please contact support to check API setup. | `tests/test_failures.py::test_missing_api_key_rejected` | Returns early with flag so missing config is never silently treated as empty output. |



## What still breaks it

- Transient `500` / `503 UNAVAILABLE` errors are not retried automatically because Day 22 restricts retries strictly to timeouts and `429`.
- `evals/score.py` does not score exact strings inside `roles` (e.g., whether `'HTML'` belongs in `roles`), so that gap is not blocked by CI.
- Transient `500` / `503 UNAVAILABLE` errors are not retried automatically because retries are restricted strictly to timeouts and `429`. During Day 25 verification, live `503` spikes caused `test_batch_run_twice_writes_once` and `test_regression_missing_company_name_is_flagged` in `tests/test_extract.py` to fail on the first attempt.
- `evals/score.py` does not score exact strings inside `roles` (e.g., whether `'HTML'` belongs in `roles`), so that gap is not blocked by CI.


## Log excerpt

```text
2026-12-31T11:18:38.084802+00:00 id=83de635a event=start detail=file=empty.txt
2026-12-31T11:18:38.089564+00:00 id=83de635a event=end detail=status=rejected reason=invalid_input_empty
2026-12-31T11:18:38.097096+00:00 id=af58f0df event=start detail=file=data/dirty/garbage_image.txt
2026-12-31T11:18:38.097096+00:00 id=af58f0df event=end detail=status=rejected reason=invalid_input_binary
2026-12-31T11:18:39.967623+00:00 id=7d52bc48 event=start detail=file=ok.txt
2026-12-31T11:18:40.032365+00:00 id=7d52bc48 event=warning detail=reason=429 attempt=1/3 backoff_jitter=1.33s
2026-12-31T11:18:40.038873+00:00 id=7d52bc48 event=end detail=status=ok flags=
2026-12-31T11:18:40.046007+00:00 id=507534c0 event=start detail=file=bad.txt
2026-12-31T11:18:40.048968+00:00 id=507534c0 event=end detail=status=failed reason=ValueError attempt=1/3
2026-12-31T11:18:40.051631+00:00 id=70d5260e event=start detail=file=timeout_case.txt
```

## Cost per run, measured

Rates from Gemini API pricing page (`ai.google.dev/pricing`, checked 2026-12-31) for `gemini-3.5-flash-lite`: Input `$0.30`/1M, Output `$2.50`/1M, Cached `$0.03`/1M, at `₹93.45`/USD.

| What I ran | Tokens per input (avg) | Cost per input (₹) | Time per input (s) |
|---|---:|---:|---:|
| Before prompt lever (10 inputs: `01-inputs/` + `data/dirty/`) | 1328.4 in / 195.6 out / 0 cached | ₹0.08294 | ~2.6s |
| After shortening `src/prompt.txt` (same 10 inputs) | 1077.4 in / 207.8 out / 0 cached | ₹0.07875 (−5.05%) | ~2.3s |


## AI draft → my changes

- **Drafted with:** AI tool (for initial retry loop, test stubs, and table formatting) + my own Day 9 spec (`docs/spec.md`) and live terminal runs.
- **What I changed, and why** (at least two changes):
  - Moved empty, binary/garbage, and length checks above the `GEMINI_API_KEY` check in `src/extract.py` because `data/dirty/garbage_image.txt` was returning `api_key_missing` instead of `invalid_input`.
  - Changed the reject flag name from `invalid_binary_input` / `empty_input` to `invalid_input` so the code and tests match my Day 9 table in `docs/spec.md`.
- **What the AI got wrong or missed here:** The initial AI draft put input validation below the API key check, used different flag names than `docs/spec.md`, and previously tried mocking `validate_or_retry` instead of `google.genai.Client` (causing a live `400 INVALID_ARGUMENT` call).
- **The one line in this file I would defend hardest:** Broad `except Exception` blocks were removed/avoided—only timeouts and `429` retry, and every other error raises loudly instead of returning `{}`.
