from src.extract import NoticeExtraction, validate_or_retry
from src.extract import extract_notice


def test_broken_invalid_json_flags_shape_invalid():
    out = validate_or_retry("{not valid json", "input_1.txt", retry_fn=lambda _: "still broken")
    assert "shape_invalid" in out["flags"]


def test_broken_wrong_type_flags_shape_invalid():
    bad = '{"source_file": "input_1.txt", "roles": "not-a-list", "ctc_min_lpa": "six"}'
    out = validate_or_retry(bad, "input_1.txt", retry_fn=lambda _: bad)
    assert "shape_invalid" in out["flags"]


def test_broken_output_succeeds_on_retry():
    bad = '{"source_file": "input_1.txt", "ctc_min_lpa": "bad-number"}'
    good = NoticeExtraction(source_file="input_1.txt", company_name="ChicMic Studios", flags=["deadline_missing"]).model_dump_json()
    out = validate_or_retry(bad, "input_1.txt", retry_fn=lambda _: good)
    assert "shape_invalid" not in out["flags"]
    assert out["company_name"] == "ChicMic Studios"

from src.extract import extract_cgpa

def test_cgpa_rule_four_cases():
    assert extract_cgpa("CGPA 7.5") == 7.5
    assert extract_cgpa("7.5 CGPA") == 7.5
    assert extract_cgpa("min CGPA: 8.25") == 8.25
    assert extract_cgpa("6 LPA") is None

from src.extract import NoticeExtraction, run_batch


def test_property_roles_and_flags_valid_types():
    out = NoticeExtraction(
        source_file="input_1.txt",
        company_name="ChicMic Studios",
        roles=["QA", "HTML"],
        flags=["deadline_missing", "apply_link_missing"],
    ).model_dump()
    assert "QA" in out["roles"]
    assert "deadline_missing" in out["flags"]
    assert isinstance(out["roles"], list)


def test_batch_run_twice_writes_once():
    items = [
        ("input_1.txt", "Company: ChicMic Studios\nRole: QA"),
        ("input_2.txt", "Company: Mindseekers\nRole: Sales"),
    ]
    first_results, seen = run_batch(items)
    second_results, seen = run_batch(items, seen)
    assert len(first_results) == 2
    assert len(second_results) == 0
    assert len(seen) == 2

def test_missing_company_name_is_flagged():
    text = "Role: Associate Analyst – Cyber Security\nLocation: Panchkula, Haryana"
    result = extract_notice(text, "01-inputs/input_3.txt")
    assert result["company_name"] is None
    assert "company_name_missing" in result["flags"]

def test_eval_cases_run_all_rows():
    import json, time
    from pathlib import Path
    from src.extract import read_notice

    rows = [json.loads(line) for line in Path("evals/cases.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
    assert len(rows) == 8
    for row in rows:
        for attempt in range(3):
            try:
                out = extract_notice(read_notice(row["input_file"]), row["input_file"])
                assert "flags" in out
                break
            except Exception as e:
                if "503" in str(e) and attempt < 2:
                    time.sleep(3)
                    continue
                raise

def test_extract_notice_does_not_swallow_unexpected_errors(monkeypatch):
    import pytest
    import google.genai as genai
    import src.extract as ex

    monkeypatch.setenv("GEMINI_API_KEY", "fake-key")

    def boom(*args, **kwargs):
        raise RuntimeError("real failure")

    monkeypatch.setattr(genai, "Client", boom)
    with pytest.raises(RuntimeError, match="real failure"):
        ex.extract_notice("Company: Acme", "data/dirty/01_removed_field.txt")


def test_regression_missing_company_name_is_flagged():
    from src.extract import read_notice, extract_notice

    out = extract_notice(read_notice("01-inputs/input_3.txt"), "01-inputs/input_3.txt")
    assert out["company_name"] is None
    assert "company_name_missing" in out["flags"]
