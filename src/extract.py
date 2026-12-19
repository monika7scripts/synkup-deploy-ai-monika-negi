import json
import re
from pathlib import Path
from typing import Any


def read_notice(path: str | Path) -> str:
    p = Path(path)
    return p.read_text(encoding="utf-8") if p.exists() else ""


def extract_notice(text: str, source_file: str = "input.txt") -> dict[str, Any]:
    """Thin end-to-end v0.1 extractor: text in, all 13 spec fields out."""
    urls = re.findall(r"https?://[^\s)>]+", text)
    apply_link = urls[0] if urls else None

    flags = []
    if not apply_link:
        flags.append("apply_link_missing")

    return {
        "source_file": source_file,
        "company_name": None,
        "roles": [],
        "location": None,
        "ctc_raw": None,
        "ctc_min_lpa": None,
        "ctc_max_lpa": None,
        "stipend_raw": None,
        "stipend_monthly_inr": None,
        "deadline_date": None,
        "apply_link": apply_link,
        "company_website": None,
        "flags": flags,
    }


if __name__ == "__main__":
    sample_path = Path("01-inputs/input_1.txt")
    sample_text = read_notice(sample_path)
    result = extract_notice(sample_text, source_file=str(sample_path))
    print(json.dumps(result, indent=2))
