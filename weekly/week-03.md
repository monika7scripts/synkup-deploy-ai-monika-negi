# Week 3 Report — Extract Track

## Built
- Added 6 messy test inputs in `data/dirty/` and logged failure labels in `docs/findings.md` (Day 12).
- Added `src/prompt.txt`, Pydantic `NoticeExtraction` validation with 1 retry and `shape_invalid` fallback, plus 3 broken-output tests (Day 13).
- Completed `docs/decisions.md`, implemented regex `extract_cgpa()` rule with 4 asserts, timed runs with `perf_counter`, and logged costs (Day 14).
- Added 5-run stability table, property test, and SHA-256 hash-based batch deduplication in `src/extract.py` (Day 15).
- Added GitHub Actions CI (`.github/workflows/ci.yml`) and updated `README.md` with clear install, test, and run steps (Day 16).

## Broke
- Running plain `pytest` on Windows threw `ModuleNotFoundError: No module named 'src'`.
- Timing runs without `GEMINI_API_KEY` set returned early with `api_key_missing` (`0.0015s` / `0.0010s`) instead of calling the live API.
- `README.md` was missing exact package names, the `GEMINI_API_KEY` env var name, and a sample run command.

## Fixed
1. Switched test and CI commands to `python -m pytest` so the project root is always on `sys.path`.
2. Updated `README.md` with `pip install pytest pydantic google-genai`, `GEMINI_API_KEY` setup, and a copy-paste sample run command.

## Next
- Run live API timing and token checks with `GEMINI_API_KEY` configured.
- Complete mid-point review and DocVault uploads.
