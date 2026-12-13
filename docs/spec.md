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