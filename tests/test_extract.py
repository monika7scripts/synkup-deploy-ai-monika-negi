from pathlib import Path
from src.extract import extract_notice, read_notice

REQUIRED_KEYS = {
    "source_file",
    "company_name",
    "roles",
    "location",
    "ctc_raw",
    "ctc_min_lpa",
    "ctc_max_lpa",
    "stipend_raw",
    "stipend_monthly_inr",
    "deadline_date",
    "apply_link",
    "company_website",
    "flags",
}


def test_extract_notice_has_all_required_keys():
    sample_path = Path("01-inputs/input_1.txt")
    text = read_notice(sample_path) if sample_path.exists() else "Sample notice"
    output = extract_notice(text, source_file=str(sample_path))
    assert REQUIRED_KEYS.issubset(output.keys())
