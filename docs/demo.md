# 3-Minute Demo Plan — Placement Notice Extractor

- **Audience:** Placement Coordinator (non-technical owner who reads incoming notices and maintains the student placement sheet)
- **One thing they leave knowing:** This tool extracts structured fields from plain `.txt` placement notices in ~2 seconds for under ₹0.08 per notice—and clearly flags missing, corrupted, or incomplete data instead of silently guessing.
- **The ask:** "Run it on next week's batch of placement notices and tell me every row where a field is wrong or missing."

## Beat Sheet (Total: 3:00)

| Time | Beat | What I show / say |
|---|---|---|
| **0:00 – 0:20** | The problem | Placement notices arrive as messy text with different formats, missing deadlines, or renamed garbage files. Manually copying company, role, CTC, location, and deadline into a spreadsheet is slow and error-prone. |
| **0:20 – 1:20** | Real input and output | Open a real notice (`01-inputs/input_1.txt`) and show the extracted JSON output: clean fields plus automatic flags (`deadline_missing`, `apply_link_missing`) so the coordinator knows what still needs a quick check. Mention measured cost (`₹0.07875` per notice, ~`₹79` per 1,000 notices). |
| **1:20 – 2:10** | A case the tool gets wrong | Show a hard/edge case: missing `company_name` (`01-inputs/input_3.txt`) and our gap on exact `roles` strings in scoring. Point out that instead of inventing a company name, it leaves it `null` and explicitly adds `company_name_missing`. |
| **2:10 – 2:35** | What the tool will not do | It will not process blank files, binary/image files renamed to `.txt` (`invalid_input`), or oversized notices (`> 100,000` chars). It will not silently swallow unexpected code errors, and it currently does not auto-retry transient `503` spikes. |
| **2:35 – 3:00** | The ask | Ask the Placement Coordinator: *"Run it on next week's notices and tell me where it is wrong."* Agree on how they will flag errors back. |
| **3:00** | Stop | End cleanly. Open for questions only after stopping the timer. |

## Rehearsal Log

- **Planned time:** `3:00`
- **Actual time:** `2:48`
- **What I cut:** Cut the explanation of `retry-after`/backoff jitter, `run.log` formatting, and the USD-to-INR token math—the Placement Coordinator only needs the cost per notice (₹0.079), what gets flagged, and what the tool rejects.

## Known Limitation (From Evals)

- **Eval stat:** `apply_link` (or `ctc_min_lpa` / `ctc_max_lpa`) **fails 2 of 8** cases in `evals/score.py` (`6/8` exact match).
- **Input:** `[paste the exact filename from evals/cases.jsonl that failed, e.g., 01-inputs/input_X.txt]`
- **Wrong output:** `[paste the wrong value returned by the extractor vs. expected value]`
- **Reason:** `[e.g., the notice formatted the URL/salary ambiguously, or the model pulled a footer/partial value instead of leaving it null]`
- **What a fix takes:** Tighten the extraction rule in `src/prompt.txt` for that field and add a targeted regression test in `tests/test_extract.py` (plus exact `roles` scoring in `evals/score.py`).
- **How the tool stays safe today:** Missing or unverified fields are surfaced explicitly in `flags` (e.g., `apply_link_missing`, `salary_missing`, `company_name_missing`) so the Placement Coordinator verifies flagged rows manually instead of blindly publishing them.

### Owner's reaction
- **Owner:** Placement Coordinator
- **Reaction:** Pending — shared limitation with owner, awaiting reply.

