# Day 3: v0 Extraction Audit & Token Log

## 1. Expected Mistake (Written Before Running)
- **Prediction:** Because our v0 prompt is intentionally simple and asks for a single JSON object with a `deadline` and `ctc` field, I expect the model to either **invent** a deadline date when none exists in the notice, or **drift in format / omit** details on multi-role notices (like MindSeekers, which has two different CTC figures for MCA/MBA vs. BCA/BBA).

## 2. Token & Cost Log (₹ INR)
*(Calculated using Gemini Flash rates: $0.15 / 1M input tokens, $0.60 / 1M output tokens at ₹85/USD)*

| Input File | Tokens In | Tokens Out | Est. Cost (₹) |
| :--- | :--- | :--- | :--- |
| input_1.txt (ChicMic) | 553 | 133 | ₹0.013834 |
| input_2.txt (MindSeekers) | 482 | 135 | ₹0.013031 |
| input_3.txt (Grazitti) | 1114 | 141 | ₹0.021395 |
| **Total** | **2149** | **409** | **₹0.048260** |

## 3. Wrong / Imperfect Fields Audit (4 Labelled Fields)

1. **Field:** `location` (Input 2 — MindSeekers) — **Label:** `omission`
   - **Model Output:** `"location": null`
   - **Source Quote:** `"SALES | INSIDE SALES | NOIDA"` and `"MARKETING | LEADS GENERATION | NOIDA"`
   - **Why it is wrong:** The job location (`NOIDA`) is explicitly stated twice in the job description table, yet the model completely missed it and returned `null`.

2. **Field:** `apply_link` (Input 2 — MindSeekers) — **Label:** `overconfidence`
   - **Model Output:** `"apply_link": "mindseekers.live"`
   - **Source Quote:** `"mindseekers.live"`
   - **Why it is wrong:** `mindseekers.live` is only the company's general website footer, not an application link or form, yet the model confidently treated it as an `apply_link`.

3. **Field:** `company_name` (Input 3 — Grazitti) — **Label:** `omission`
   - **Model Output:** `"company_name": null`
   - **Source Quote:** `"Grazitti Creating Intelligent Experiences"`
   - **Why it is wrong:** The company name appears at the very top of the notice header, but the model failed to extract it and returned `null`.

4. **Field:** `ctc_lpa` & `apply_link` across Inputs 1–3 — **Label:** `format drift`
   - **Model Output:** Input 1 `ctc_lpa`: `"2.64 - 3.6 LPA"`, Input 2 `ctc_lpa`: `"₹8.0 LPA (Engineering/MBA/MCA) / ₹5.5 LPA (BBA/BCA)"`; Input 1 `apply_link`: `null` vs. Input 2 `apply_link`: `"mindseekers.live"`
   - **Source Quote:** `"www.chicmicstudios.in"` (Input 1) vs. `"mindseekers.live"` (Input 2)
   - **Why it is wrong:** The model inconsistently extracted a bare domain footer as `apply_link` in Input 2 while ignoring the identical footer format in Input 1, and mixed currency symbols (`₹`) and degree-tier strings inconsistently in `ctc_lpa`.