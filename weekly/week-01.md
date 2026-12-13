# Week 01: monika7scripts

> **Use AI, and use your brain.** You can draft this file with an AI tool. The file counts only if it is about your data, your owner and your choices.
>
> - Point every claim to evidence in your repo: a file, a test, a number you measured, or your owner's own words.
> - Be ready to explain any line without notes. The reviewers pick lines and ask you why.
> - Fill in the box at the end. Say what the AI drafted, what you changed, and what the AI got wrong.
>
> A rough page that is clearly yours scores higher than a polished, generic page.

> Commit this file and post it on synKup, in the cohort channel. Do both before your ARKA interview. ARKA reads this file first and starts the conversation from it. You write the update once. You do not write a separate report.
>
> This file takes about fifteen minutes. If it takes an hour, you are polishing.

## What I built this week

- Initialized public repository `synkup-deploy-ai-monika-negi` on the **Extract** track with `.gitignore`, `README.md`, `SYNKUP.md`, and smoke test `tests/test_basic.py` (commit `7f62c96`).
- Collected and anonymized 5 real campus placement notices (`01-inputs/input_1.txt` through `01-inputs/input_5.txt`) while keeping raw originals in ignored `data/private/` (commit `e9e2396`).
- Built and ran `scripts/extract_v0.py` using `gemini-3.5-flash-lite` on 3 notices, logging 2,149 input tokens and 409 output tokens (est. ₹0.048) in `outputs/v0_raw.json` and auditing field failures in `docs/v0_audit.md` (commit `d82908c`).
- Created `DIFFERENCES.md` comparing all 5 inputs side by side with line-cited exceptions and owner-decision questions (commit `013c79b`).
- Sent Day 5 owner questions to the Placement Coordinator (with a cohort stand-in review noted in `docs/findings.md`) and updated `DIFFERENCES.md` so general homepage footers are marked `[ABSENT]` for `apply_link` rather than treated as application URLs.

## What broke, and what I did about it

- **Model deprecation & API key restriction (`scripts/extract_v0.py`):** My initial v0 script failed because `gemini-1.5-flash` returned `404 NOT_FOUND` on the v1beta API and my first restricted API key returned `403 PERMISSION_DENIED`. I switched to an unrestricted Gemini API key in `.env` and updated the model to `gemini-3.5-flash-lite`, after which all 3 extraction calls succeeded cleanly.
- **Noisy multi-page PDF text (`input_4.txt`, `input_5.txt`):** Extracting text from placement brochures produced 558 lines (9 roles + FAQs) and 375 lines (slide artifacts like `1b Besant Technologies`), showing that a single-record flat schema cannot handle multi-role proposals without an explicit owner rule.

## What I got wrong

- On Monday, I assumed every campus placement notice would be a short 1-page notice listing a single company, a single role, a clear CTC, and a deadline. Comparing all 5 inputs in `DIFFERENCES.md` proved that 4 of the 5 notices omit deadlines completely, 2 bundle 9 separate roles into a single brochure (`input_4.txt`, `input_5.txt`), and 1 (`input_5.txt`) is a training/placement intermediary rather than a direct employer.

## Where the model was confidently wrong

- **Overconfidence on `input_2.txt` (Mindseekers):** In `outputs/v0_raw.json`, `gemini-3.5-flash-lite` returned `"apply_link": "mindseekers.live"` by mistaking the company's bare website footer for an application link, even though no application URL appears anywhere in the notice. Caught during manual line-by-line audit in `docs/v0_audit.md`.
- **Omission on `input_2.txt` and `input_3.txt`:** The model returned `"location": null` for Mindseekers despite `"SALES | INSIDE SALES | NOIDA"` appearing twice in the table, and returned `"company_name": null` for Grazitti despite `"Grazitti"` appearing at line 1.

## Blocked

- Awaiting final confirmation from the Placement Coordinator (project owner) on whether multi-role brochures (`input_4.txt`, `input_5.txt`) should emit 1 JSON record per role or 1 record per notice; proceeding with a stand-in cohort review and explicit `ASSUMING` rules in `docs/findings.md` so work is not blocked.

## Help I gave

- Shared my Day 3 v0 extraction failure audit (`Overconfidence` on footer URLs and `Omission` on tabular locations) on the synKup cohort feed (`Shipped`) so batchmates testing placement PDFs watch out for homepage footers and multi-column tables.

## Growth

- Posted Day 3 v0 extraction findings on the synKup cohort feed (`Shipped`).
- Posted Week 1 status update and Day 5 owner-review questions in the synKup cohort channel.

## Next week

- Define the formal v1 JSON output schema and boundary rules in `docs/spec.md` (Days 6–10) based on the owner/stand-in decisions.
- Create `evals/golden/*.json` ground-truth files for the 5 inputs and write initial `pytest` spec tests in `tests/` (Days 6–7).

---

## AI draft → my changes

- **Drafted with:** Gemini (used to structure the Week 1 summary from my git commit history, `outputs/v0_raw.json`, and `DIFFERENCES.md`).
- **What I changed, and why:**
  - Replaced placeholder commit references with my actual commit hashes (`7f62c96`, `e9e2396`, `d82908c`, `013c79b`) and exact measured token counts (`2,149` in / `409` out, `₹0.048`).
  - Clarified under `Blocked` that the Placement Coordinator is the project owner and a cohort stand-in review was used on Day 5 while awaiting their reply.
- **What the AI got wrong or missed here:** Initially did not include the API `404`/`403` debugging issue from Day 3 under `What broke`, which was the main blocker before `scripts/extract_v0.py` ran successfully.
- **The one line in this file I would defend hardest:** `On Monday, I assumed every campus placement notice would be a short 1-page notice listing a single company, a single role, a clear CTC, and a deadline—comparing all 5 inputs in DIFFERENCES.md proved that 4 of 5 omit deadlines and 2 bundle 9 roles into one brochure.`