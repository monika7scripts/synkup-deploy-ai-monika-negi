import pytest
import src.extract as ex


def test_empty_input_rejected(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "fake-key")
    out = ex.extract_notice("   ", "empty.txt")
    assert "invalid_input" in out["flags"]


def test_garbage_binary_file_rejected(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "fake-key")
    garbage = "\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x01\x00"
    out = ex.extract_notice(garbage, "data/dirty/garbage_image.txt")
    assert "invalid_input" in out["flags"]


def test_truncated_model_reply_flagged():
    bad_json = '{"company_name": "Acme", "roles": ["SDE'
    out = ex.validate_or_retry(bad_json, source_file="cutoff.txt", retry_fn=lambda _: bad_json)
    assert "shape_invalid" in out["flags"]


def test_retry_only_on_429_and_timeout(monkeypatch):
    import google.genai as genai
    monkeypatch.setenv("GEMINI_API_KEY", "fake-key")
    monkeypatch.setattr("time.sleep", lambda _: None)

    calls = {"n": 0}

    class FakeModels:
        def generate_content(self, **kwargs):
            calls["n"] += 1
            if calls["n"] == 1:
                raise RuntimeError("429 RESOURCE_EXHAUSTED")
            class Resp:
                text = '{"company_name": "Acme", "source_file": "ok.txt", "flags": []}'
            return Resp()

    class FakeClient:
        def __init__(self, api_key):
            self.models = FakeModels()

    monkeypatch.setattr(genai, "Client", FakeClient)
    out = ex.extract_notice("Company: Acme", "ok.txt")
    assert calls["n"] == 2
    assert out["company_name"] == "Acme"


def test_non_retryable_error_raises_immediately(monkeypatch):
    import google.genai as genai
    monkeypatch.setenv("GEMINI_API_KEY", "fake-key")
    calls = {"n": 0}

    class FakeModels:
        def generate_content(self, **kwargs):
            calls["n"] += 1
            raise ValueError("400 INVALID_ARGUMENT")

    class FakeClient:
        def __init__(self, api_key):
            self.models = FakeModels()

    monkeypatch.setattr(genai, "Client", FakeClient)
    with pytest.raises(ValueError, match="400 INVALID_ARGUMENT"):
        ex.extract_notice("Company: Acme", "bad.txt")
    assert calls["n"] == 1


def test_forced_timeout_retries_3_tries_and_logs(monkeypatch):
    import google.genai as genai

    monkeypatch.setenv("GEMINI_API_KEY", "fake-key")
    sleeps = []
    monkeypatch.setattr("time.sleep", lambda s: sleeps.append(s))
    calls = {"n": 0}

    class FakeModels:
        def generate_content(self, **kwargs):
            calls["n"] += 1
            raise TimeoutError("request timed out")

    class FakeClient:
        def __init__(self, api_key):
            self.models = FakeModels()

    monkeypatch.setattr(genai, "Client", FakeClient)
    with pytest.raises(TimeoutError):
        ex.extract_notice("Company: Acme", "timeout_case.txt")

    assert calls["n"] == 3
    assert len(sleeps) == 2
    assert sleeps[1] > sleeps[0] - 0.5  # exponential backoff + jitter


def test_forced_429_standin_uses_retry_after_and_stops_at_3(monkeypatch):
    import google.genai as genai

    monkeypatch.setenv("GEMINI_API_KEY", "fake-key")
    sleeps = []
    monkeypatch.setattr("time.sleep", lambda s: sleeps.append(s))
    calls = {"n": 0}

    class Fake429Error(RuntimeError):
        def __init__(self):
            super().__init__("429 too many requests")
            self.retry_after = 3

    class FakeModels:
        def generate_content(self, **kwargs):
            calls["n"] += 1
            raise Fake429Error()

    class FakeClient:
        def __init__(self, api_key):
            self.models = FakeModels()

    monkeypatch.setattr(genai, "Client", FakeClient)
    with pytest.raises(Fake429Error):
        ex.extract_notice("Company: Acme", "rate_limit_case.txt")

    assert calls["n"] == 3
    assert sleeps == [3.0, 3.0]


def test_forced_context_limit_exceeded_rejected(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "fake-key")
    huge_text = "A" * 100_001
    out = ex.extract_notice(huge_text, "too_long.txt")
    assert "context_limit_exceeded" in out["flags"]


def test_forced_invalid_json_retries_once_then_rejects():
    calls = {"n": 0}

    def retry_fn(_err):
        calls["n"] += 1
        return "{still broken"

    out = ex.validate_or_retry("{not valid json", source_file="invalid_json.txt", retry_fn=retry_fn)
    assert calls["n"] == 1
    assert "shape_invalid" in out["flags"]

def test_missing_api_key_rejected(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    out = ex.extract_notice("Company: Acme", "no_key.txt")
    assert "api_key_missing" in out["flags"]
