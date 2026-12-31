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
| Timeout or HTTP `429` rate limit | Retry (max 2, `5s → 15s` for `429`) | The service is temporarily busy. Retrying automatically—please wait a moment. | `tests/test_failures.py::test_retry_only_on_429_and_timeout` | Day 9 spec also retried `500`/`503`; Day 22 narrowed retries to only timeouts and `429`. |
| Non-retryable API/code error (`400`, `RuntimeError`) | Reject (raise) | Could not process this notice right now. Check the input and configuration, then try again. | `tests/test_failures.py::test_non_retryable_error_raises_immediately` | Broad `except` blocks risked hiding bugs; now unexpected errors raise immediately. |
| Input exceeds context limit (`> 100,000` chars) | Reject (`context_limit_exceeded`) | This notice is too long to process. Please split it into smaller files and retry. | Guard in `src/extract.py::extract_notice` (no unit test yet) | Added a hard character limit check before the API call. |
| Missing `GEMINI_API_KEY` | Reject (`api_key_missing`) | Extraction is not configured right now. Please contact support to check API setup. | Existing key-missing check in `tests/test_extract.py` | Returns early with flag so missing config is never silently treated as empty output. |

## What still breaks it

- Transient `500` / `503 UNAVAILABLE` errors are not retried automatically because Day 22 restricts retries strictly to timeouts and `429`.
- `context_limit_exceeded` (`len(text) > 100_000`) has a guard in `src/extract.py`, but no dedicated unit test in `tests/test_failures.py` yet.
- `evals/score.py` does not score exact strings inside `roles` (e.g., whether `'HTML'` belongs in `roles`), so that gap is not blocked by CI.
- Real cost/time measurements and `run.log` output for Day 22–25 bad-input runs still need to be recorded below.

## Log excerpt

[Paste 10 real lines from `run.log` for a run on bad input before closing this file on Day 25.]

## Cost per run, measured

| What I ran | Tokens per input | Cost per input (₹) | Time per input (s) |
|---|---|---|---|
| Day 9 baseline (`outputs/v0_raw.json`, estimate) | ~400–3,500 input + ~150–250 output | ~₹0.004–₹0.03 | `[fill in measured s]` |
| `data/dirty/` + garbage + truncated reply (Day 22–25) | `[fill in measured tokens]` | `[fill in measured ₹]` | `[fill in measured s]` |

---

## AI draft → my changes

- **Drafted with:** AI tool (for initial retry loop, test stubs, and table formatting) + my own Day 9 spec (`docs/spec.md`) and live terminal runs.
- **What I changed, and why** (at least two changes):
  - Moved empty, binary/garbage, and length checks above the `GEMINI_API_KEY` check in `src/extract.py` because `data/dirty/garbage_image.txt` was returning `api_key_missing` instead of `invalid_input`.
  - Changed the reject flag name from `invalid_binary_input` / `empty_input` to `invalid_input` so the code and tests match my Day 9 table in `docs/spec.md`.
- **What the AI got wrong or missed here:** The initial AI draft put input validation below the API key check, used different flag names than `docs/spec.md`, and previously tried mocking `validate_or_retry` instead of `google.genai.Client` (causing a live `400 INVALID_ARGUMENT` call).
- **The one line in this file I would defend hardest:** Broad `except Exception` blocks were removed/avoided—only timeouts and `429` retry, and every other error raises loudly instead of returning `{}`.
