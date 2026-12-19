from src.extract import NoticeExtraction, validate_or_retry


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
