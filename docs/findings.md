# Day 2 Findings

## Notes from Reading Input 1 (ChicMic Studios JD)
- **Observed:** Company name is ChicMic Studios, location is Mohali, job title is "QA, HTML", and CTC is "2.64 - 3.6 LPA" with a 10K/month internship stipend.
- **Observed:** There is no application deadline date anywhere in the document.
- **Observed:** Some inputs (like Relinns and Besant) are 10 to 26 pages long and list multiple job roles in one file instead of just one role.
- **Assumed:** When a notice has no application deadline, the placement cell shares the deadline separately in a message.
- **Assumed:** For multi-role files, the extractor should extract one record per job role or list all roles together.
- **Question:** For notices with multiple roles and different CTCs (like MindSeekers having 8.0 LPA for MCA/MBA and 5.5 LPA for BCA/BBA), how should the extractor store the CTC field?

## Field Table (Covering 3 Inputs)

| Field | Type | Input 1 (ChicMic) | Input 2 (MindSeekers) | Input 3 (Grazitti) |
| :--- | :--- | :--- | :--- | :--- |
| company_name | string | filled | filled | filled |
| job_title | string | filled | filled | filled |
| location | string | filled | filled | filled |
| ctc | string | filled | filled | missing |
| stipend | string | filled | missing | missing |
| deadline | date | missing | missing | missing |