# Week 2 Report — Placement Notice Extractor (Extract Track)

- **Repo:** [https://github.com/monika7scripts/synkup-deploy-ai-monika-negi](https://github.com/monika7scripts/synkup-deploy-ai-monika-negi)
- **What I shipped this week:**
  - Completed `docs/spec.md` covering input/output schema, 4 testable rules (`salary_missing`, `apply_link_missing`, tabular location deduplication, `deadline_missing`), explicit scope boundaries (moved 9-role brochure splitting out of scope for the 3-minute demo), student eligibility decision boundary, 6-row failure behaviour table, and `gemini-3.5-flash-lite` model/cost plan (₹0.004–₹0.03 per notice, ₹5.00 run cap).
  - Created golden test pairs in `evals/golden/ordinary_chicmic.json` and `evals/golden/awkward_mindseekers.json`.
  - Clarified single-notice `roles` array normalization in `docs/spec.md`.
- **Owner & senior/alumnus outreach status:**
  - Sent overview asking `"Would this help?"` to Placement Coordinator (owner) and senior/alumnus in tech (`no reply` yet).
- **Next week (Week 3):** Implement `v1.0` extractor + `evals/` test runner against golden files and failure cases.