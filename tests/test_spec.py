import pathlib
import pytest


def run_extractor(input_path: str) -> dict:
    """Stub wrapper until src/extract.py is implemented on Day 11."""
    from src.extract import extract_notice  # noqa: PLC0415

    text = pathlib.Path(input_path).read_text(encoding="utf-8")
    return extract_notice(text, source_file=input_path)


@pytest.mark.xfail(reason="Day 7 spec test: src/extract.py not implemented until Day 11")
def test_missing_salary_returns_null_and_flag():
    """Rule 1 (Extract track): input_3.txt has no CTC or stipend."""
    result = run_extractor("01-inputs/input_3.txt")
    assert result["ctc_raw"] is None
    assert result["ctc_min_lpa"] is None
    assert result["ctc_max_lpa"] is None
    assert result["stipend_raw"] is None
    assert result["stipend_monthly_inr"] is None
    assert "salary_missing" in result["flags"]


@pytest.mark.xfail(reason="Day 7 spec test: src/extract.py not implemented until Day 11")
def test_homepage_footer_not_used_as_apply_link():
    """Rule 2: mindseekers.live is company_website, not apply_link."""
    result = run_extractor("01-inputs/input_2.txt")
    assert result["apply_link"] is None
    assert result["company_website"] == "mindseekers.live"
    assert "apply_link_missing" in result["flags"]


@pytest.mark.xfail(reason="Day 7 spec test: src/extract.py not implemented until Day 11")
def test_tabular_location_extracted_and_deduplicated():
    """Rule 3: NOIDA appears twice in input_2.txt table and must return 'NOIDA'."""
    result = run_extractor("01-inputs/input_2.txt")
    assert result["location"] == "NOIDA"