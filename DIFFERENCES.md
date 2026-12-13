# DIFFERENCES: how the inputs disagree

> **Use AI, and use your brain.** You can draft this file with an AI tool. The file counts only if it is about your data, your owner and your choices.
>
> - Point every claim to evidence in your repo: a file, a test, a number you measured, or your owner's own words.
> - Be ready to explain any line without notes. The reviewers pick lines and ask you why.
> - Fill in the box at the end. Say what the AI drafted, what you changed, and what the AI got wrong.
>
> A rough page that is clearly yours scores higher than a polished, generic page.

> You write this file on day 4. Five real inputs live in `01-inputs/`, unedited. This file shows what they disagree about.

## The inputs

| # | File | Where it came from | Format |
|---|---|---|---|
| 1 | `01-inputs/input_1.txt` | Campus placement drive notice (ChicMic Studios) | Plain text extracted from PDF |
| 2 | `01-inputs/input_2.txt` | Campus placement drive notice (Mindseekers) | Plain text extracted from tabular PDF |
| 3 | `01-inputs/input_3.txt` | Campus placement drive notice (Grazitti) | Plain text extracted from multi-section JD PDF |
| 4 | `01-inputs/input_4.txt` | Campus placement proposal (Relinns Technologies) | Plain text extracted from 558-line brochure PDF |
| 5 | `01-inputs/input_5.txt` | Campus recruitment proposal (Besant Technologies) | Plain text extracted from 375-line slide-deck PDF |

## Side by side

Use one row per input and one column per field, with 6 columns or fewer. Mark each cell that is absent, empty or odd.

| Input | Company Name | Job Title | Location | CTC / Stipend | Deadline / Apply Link |
|---|---|---|---|---|---|
| `01-inputs/input_1.txt` | ChicMic Studios | QA, HTML `[ODD: 2 roles comma-separated]` | Mohali | 2.64 - 3.6 LPA / 10K per month stipend | Deadline: `[ABSENT]` / Apply: `[ABSENT — homepage footer www.chicmicstudios.in only]` |
| `01-inputs/input_2.txt` | Mindseekers | Business Development Executive / Pre-Sales Executive `[ODD: dual title]` | NOIDA `[ODD: repeated twice in table]` | ₹8.0 LPA (Engineering/MBA/MCA) / ₹5.5 LPA (BBA/BCA) `[ODD: 2 degree tiers]` | Deadline: `[ABSENT]` / Apply: `[ABSENT — homepage footer mindseekers.live only]` |
| `01-inputs/input_3.txt` | Grazitti `[ODD: tagline header only]` | Associate Analyst – Cyber Security | Panchkula, Haryana | `[ABSENT]` | Deadline: `[ABSENT]` / Apply: `[ABSENT]` |
| `01-inputs/input_4.txt` | Relinns (`Relinns Technologies`) | 9 roles: MEAN/MERN, AI Engineer, QA, BD, Graphic Design, Content Writer, Product Mgmt, Project Mgmt, Digital Marketing `[ODD: 9 separate JDs in 1 PDF]` | `[ABSENT]` `[ODD: states "in-office" on line 301 without city]` | ₹6.00 LPA CTC + ₹20,000 / month stipend (6-month training) | Deadline: `[ABSENT]` / Apply: `[ABSENT — HR email hr@relinns.com & homepage www.relinns.com only]` |
| `01-inputs/input_5.txt` | Besant Technologies `[ODD: training/placement partner, not direct employer]` | 9 roles: Full Stack, AI/ML, Cloud, Software Tester, Data Analyst, Data Scientist, Cyber Security, DevOps, UI/UX `[ODD: 9 roles]` | Chennai \| Bangalore `[ODD: multiple branches across South India]` | ₹3 - ₹8 LPA `[ODD: role-specific bands from ₹3-7.5 LPA to ₹4-8 LPA]` | Deadline: `[ABSENT]` / Apply: `[ABSENT — homepage https://www.besanttechnologies.com/ & phone numbers only]` |

## Patterns

List what most inputs have in common.

- **Missing deadlines and application links:** All 5 notices lack an explicit `deadline_date` and direct application portal URL; 4 of the 5 include only a general company website footer or HR contact email.
- **Varying compensation shapes:** Compensation appears as stipend + CTC range (`input_1.txt`), degree-tiered LPA figures (`input_2.txt`), completely absent (`input_3.txt`), flat CTC + training stipend (`input_4.txt`), or per-role salary ranges (`input_5.txt`).
- **Multiple roles per PDF:** Four of the five files advertise more than one role (2 roles in `input_1.txt` and `input_2.txt`; 9 roles each in `input_4.txt` and `input_5.txt`).
- **Inconsistent location formatting:** Location varies from a single city (`Mohali`), city + state (`Panchkula, Haryana`), repeated table cell (`NOIDA`), multi-city branches (`Chennai | Bangalore`), to completely omitted (`input_4.txt`).

## Exceptions

List each input that breaks a pattern. Cite the file and the line.

- **`01-inputs/input_1.txt`, lines 1–10:** Combines two distinct job roles (`QA, HTML`) on one line and pairs a monthly internship stipend (`10K per month`) with a post-internship range (`2.64 - 3.6 LPA`).
- **`01-inputs/input_2.txt`, lines 1–15:** Splits CTC into two degree-dependent tiers (`₹8.0 LPA` for Engineering/MBA/MCA vs. `₹5.5 LPA` for BBA/BCA) and repeats `NOIDA` twice inside a pipe-delimited table (`SALES | INSIDE SALES | NOIDA` and `MARKETING | LEADS GENERATION | NOIDA`).
- **`01-inputs/input_3.txt`, lines 1–5:** Company name (`Grazitti`) appears only inside the opening tagline (`Grazitti Creating Intelligent Experiences`) with no labelled company field, and both CTC and stipend are absent.
- **`01-inputs/input_4.txt`, lines 30–51, lines 201–206, & line 301:** Bundles 9 technical and non-technical roles into one 558-line proposal, includes a 12-month commitment/INR 40,000-per-month training recovery clause (lines 201–206), and requires `"full time (in-office) Employment"` (line 301) without naming the office city.
- **`01-inputs/input_5.txt`, lines 16–18, lines 156–167, & lines 252–254:** Acts as a campus placement/training intermediary (`2500+ Hiring Partners`, `"COMPANIES WE RECRUIT FOR"`) rather than a single direct employer, lists 9 roles with differing salary ranges (`₹3 - ₹7.5 LPA` to `₹4 - ₹8 LPA`), and contains PDF text artifacts (`1b Besant Technologies` on line 24, `15 Besant Technologies` on line 84).

## Needs an owner decision

List the conflicts that only your owner can settle.

- **Multi-role proposals (`input_4.txt`, `input_5.txt`):** Should one multi-role PDF produce one JSON record per role (9 records) or one JSON record per notice with a list of roles?
- **Degree-tiered and range CTC (`input_1.txt`, `input_2.txt`, `input_5.txt`):** Should `ctc_lpa` store raw text, split into `ctc_min_lpa` and `ctc_max_lpa` floats, or store separate fields per degree tier?
- **Training/placement intermediaries (`input_5.txt`):** Should `company_name` record `Besant Technologies` or should multi-company training partner brochures be flagged/rejected?
- **Missing deadlines (`input_1.txt`–`input_5.txt`):** Since none of the 5 notices specify an application deadline, should `deadline_date` remain nullable (`null`) rather than required?

## What I treat as canonical, and why

When two inputs disagree, one of them has to win. Say which one wins, and say why.

- **Explicit role-level tables over cover-page summaries:** When a brochure summarizes salary on a cover slide (`₹3 - ₹8 LPA` in `input_5.txt`, lines 140–155) and also gives role-specific ranges (`DevOps Engineer: ₹3 - ₹7.5 LPA` on lines 164–165), the role-specific table wins because each student applies to a specific role.
- **Absence of a dedicated application URL over general website footers:** Following Day 5 review, general company homepages (`www.chicmicstudios.in`, `mindseekers.live`, `www.relinns.com`) are treated as `company_website` rather than `apply_link`, so `apply_link` is marked `[ABSENT]` when no portal/form URL is present.

---

## AI draft → my changes

- **Drafted with:** Gemini (used to format the 5-sample comparison table and summarize recurring field shapes from my terminal line-numbered dump of `01-inputs/`).
- **What I changed, and why:**
  - Updated the `Deadline / Apply Link` column across `input_1.txt`, `input_2.txt`, `input_4.txt`, and `input_5.txt` to mark `apply_link` as `[ABSENT — homepage footer ... only]` after reviewing how `extract_v0.py` falsely treated `mindseekers.live` as an application link on Day 3.
  - Added the specific line citations from `input_4.txt` (line 301 missing city despite in-office requirement) and `input_5.txt` (lines 156–167 role-specific pay bands and line 24/84 PDF header artifacts).
- **What the AI got wrong or missed here:** The initial draft omitted the official template's `## The inputs` and `## What I treat as canonical, and why` sections and initially listed homepage URLs as odd `apply_link` values instead of marking `apply_link` absent.
- **The one line in this file I would defend hardest:** `General company homepages (www.chicmicstudios.in, mindseekers.live, www.relinns.com) are treated as company_website rather than apply_link, so apply_link is marked [ABSENT] when no portal/form URL is present.`