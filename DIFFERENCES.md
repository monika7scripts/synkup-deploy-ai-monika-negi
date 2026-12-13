# 5-Sample Side-by-Side Comparison

| Input File | Company Name | Job Title | Location | CTC / Stipend | Deadline / Apply Link |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `01-inputs/input_1.txt` | ChicMic Studios | QA, HTML `[ODD: two roles comma-separated]` | Mohali | 2.64 - 3.6 LPA / 10K per month stipend | Deadline: `[ABSENT]` / Apply: `[ODD: homepage footer www.chicmicstudios.in]` |
| `01-inputs/input_2.txt` | Mindseekers | Business Development Executive / Pre-Sales Executive `[ODD: dual title]` | NOIDA `[ODD: listed twice inside table]` | ₹8.0 LPA (Engineering/MBA/MCA) / ₹5.5 LPA (BBA/BCA) `[ODD: two degree tiers]` | Deadline: `[ABSENT]` / Apply: `[ODD: homepage footer mindseekers.live]` |
| `01-inputs/input_3.txt` | Grazitti `[ODD: tagline header only]` | Associate Analyst – Cyber Security | Panchkula, Haryana | `[ABSENT]` | Deadline: `[ABSENT]` / Apply: `[ABSENT]` |
| `01-inputs/input_4.txt` | Relinns (`Relinns Technologies`) | 9 roles: MEAN/MERN, AI Engineer, QA, BD, Graphic Design, Content Writer, Product Mgmt, Project Mgmt, Digital Marketing `[ODD: 9 separate JDs in one PDF]` | `[ABSENT]` `[ODD: mentions "in-office" on line 301 without city]` | ₹6.00 LPA CTC + ₹20,000 / month stipend (6-month training) | Deadline: `[ABSENT]` / Apply: `[ODD: contact email hr@relinns.com & homepage www.relinns.com]` |
| `01-inputs/input_5.txt` | Besant Technologies `[ODD: training & placement partner, not direct employer]` | 9 roles: Full Stack, AI/ML, Cloud, Software Tester, Data Analyst, Data Scientist, Cyber Security, DevOps, UI/UX `[ODD: 9 roles]` | Chennai \| Bangalore `[ODD: multiple branches across South India]` | ₹3 - ₹8 LPA `[ODD: role-specific ranges from ₹3-7.5 LPA to ₹4-8 LPA]` | Deadline: `[ABSENT]` / Apply: `[ODD: homepage https://www.besanttechnologies.com/ & 4 phone contacts]` |

## Patterns

- **Compensation (`CTC / Stipend`) has multiple shapes:** Appears as an internship stipend plus post-internship CTC range (`input_1.txt`), two degree-tiered CTC figures (`input_2.txt`), completely absent (`input_3.txt`), a uniform flat CTC + stipend across technical and non-technical roles (`input_4.txt`), and per-role salary bands from ₹3 LPA to ₹8 LPA (`input_5.txt`).
- **Role count (`Job Title`) has multiple shapes:** Single role (`input_3.txt`), two roles combined on one line (`input_1.txt`, `input_2.txt`), and multi-role brochures containing 9 separate roles (`input_4.txt`, `input_5.txt`).
- **Location has multiple shapes:** Single city (`Mohali`), city + state (`Panchkula, Haryana`), repeated inside a table (`NOIDA`), multi-city branches (`Chennai | Bangalore`), or omitted completely despite requiring in-office work (`input_4.txt`).
- **Application info (`Deadline / Apply Link`) is consistently missing:** None of the 5 samples include an application deadline or direct application form link; instead, notices end with general company homepages or HR contact details.

## Exceptions

- **`01-inputs/input_1.txt`, line 1–10:** Combines two distinct job roles (`QA, HTML`) on a single line and pairs a monthly internship stipend (`10K per month`) with a post-internship range (`2.64 - 3.6 LPA`).
- **`01-inputs/input_2.txt`, line 1–15:** Splits CTC into two degree-dependent tiers (`₹8.0 LPA` for Engineering/MBA/MCA vs. `₹5.5 LPA` for BBA/BCA) and repeats `NOIDA` twice inside a pipe-delimited table (`SALES | INSIDE SALES | NOIDA` and `MARKETING | LEADS GENERATION | NOIDA`).
- **`01-inputs/input_3.txt`, line 1–5:** Company name (`Grazitti`) appears only inside the tagline (`Grazitti Creating Intelligent Experiences`) with no labelled company field, and both CTC and stipend are absent.
- **`01-inputs/input_4.txt`, lines 30–51 & line 301:** Bundles 9 technical and non-technical roles into one 558-line proposal with a 12-month commitment/penalty clause (lines 201–206), and requires `"full time (in-office) Employment"` (line 301) without ever stating the office city.
- **`01-inputs/input_5.txt`, lines 16–18, 156–167, & 252–254:** Acts as a campus placement/training intermediary (`2500+ Hiring Partners`, `"COMPANIES WE RECRUIT FOR"`) rather than a single direct employer, lists 9 roles with differing salary ranges (`₹3 - ₹7.5 LPA` to `₹4 - ₹8 LPA`), and suffers from PDF extraction artifacts (`1b Besant Technologies` on line 24, `15 Besant Technologies` on line 84).

## Needs an owner decision

- **Multi-role brochures (`input_4.txt`, `input_5.txt`):** Should one multi-role PDF produce **one JSON record per role** (9 records) or **one JSON record per notice** with an array of roles?
- **Multi-tier / range CTC (`input_1.txt`, `input_2.txt`, `input_5.txt`):** Should `ctc_lpa` be stored as raw text, split into `ctc_min_lpa` and `ctc_max_lpa` floats, or broken down by degree/role?
- **Intermediary / training partner proposals (`input_5.txt`):** Should `company_name` record the recruitment partner (`Besant Technologies`) or be flagged/excluded as a multi-company placement drive?
- **Homepage URLs vs. `apply_link` (`input_1.txt`, `input_2.txt`, `input_4.txt`, `input_5.txt`):** When only a company homepage (`www.relinns.com`, `mindseekers.live`) or HR email (`hr@relinns.com`) appears at the end of a PDF, should `apply_link` be `null` or store the general website/contact?
- **Missing `deadline_date` across all 5 inputs:** Since none of the 5 PDFs contain an application deadline, should `deadline_date` be nullable (`null` when absent) rather than a required non-null field?