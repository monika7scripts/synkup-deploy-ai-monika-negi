import hashlib
import os
import random
import re
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Optional

from pydantic import BaseModel, ValidationError


class NoticeExtraction(BaseModel):
    source_file: str
    company_name: Optional[str] = None
    roles: list[str] = []
    location: Optional[str] = None
    ctc_raw: Optional[str] = None
    ctc_min_lpa: Optional[float] = None
    ctc_max_lpa: Optional[float] = None
    stipend_raw: Optional[str] = None
    stipend_monthly_inr: Optional[int] = None
    deadline_date: Optional[str] = None
    apply_link: Optional[str] = None
    company_website: Optional[str] = None
    flags: list[str] = []


LOG_FILE = Path("run.log")


def _log_event(event: str, input_id: str, detail: str = "") -> None:
    ts = datetime.now(timezone.utc).isoformat()
    line = f"{ts} id={input_id} event={event}"
    if detail:
        line += f" detail={detail}"
    with LOG_FILE.open("a", encoding="utf-8") as f:
        f.write(line + "\n")


def _get_retry_after(exc: Exception) -> float | None:
    val = getattr(exc, "retry_after", None)
    if val is None and hasattr(exc, "response") and getattr(exc.response, "headers", None):
        val = exc.response.headers.get("retry-after") or exc.response.headers.get("Retry-After")
    if val is None:
        return None
    try:
        return max(0.0, float(val))
    except (TypeError, ValueError):
        return None


def read_notice(path: str | Path) -> str:
    p = Path(path)
    return p.read_text(encoding="utf-8") if p.exists() else ""


def validate_or_retry(raw_json: str, source_file: str, retry_fn: Optional[Callable[[str], str]] = None) -> dict[str, Any]:
    """Validate JSON shape with Pydantic; retry once with the error, else flag shape_invalid."""
    try:
        return NoticeExtraction.model_validate_json(raw_json).model_dump()
    except ValidationError as first_err:
        if retry_fn is not None:
            fixed_raw = retry_fn(str(first_err))
            try:
                return NoticeExtraction.model_validate_json(fixed_raw).model_dump()
            except ValidationError:
                pass
        return NoticeExtraction(source_file=source_file, flags=["shape_invalid"]).model_dump()


def extract_notice(text: str, source_file: str = "input.txt", model_name: str = "gemini-3.5-flash-lite") -> dict[str, Any]:
    """Call Gemini with structured JSON schema + prompt.txt, validate shape, retry once on failure."""
    input_id = hashlib.sha256(f"{source_file}:{len(text)}".encode("utf-8")).hexdigest()[:8]
    _log_event("start", input_id, f"file={source_file}")

    if not text or not text.strip():
        _log_event("end", input_id, "status=rejected reason=invalid_input_empty")
        return NoticeExtraction(source_file=source_file, flags=["invalid_input"]).model_dump()

    if "\x00" in text or sum(1 for c in text if ord(c) < 9 or 13 < ord(c) < 32) > max(5, len(text) * 0.05):
        _log_event("end", input_id, "status=rejected reason=invalid_input_binary")
        return NoticeExtraction(source_file=source_file, flags=["invalid_input"]).model_dump()

    if len(text) > 100_000:
        _log_event("end", input_id, "status=rejected reason=context_limit_exceeded")
        return NoticeExtraction(source_file=source_file, flags=["context_limit_exceeded"]).model_dump()

    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        _log_event("end", input_id, "status=rejected reason=api_key_missing")
        return NoticeExtraction(source_file=source_file, flags=["api_key_missing"]).model_dump()

    from google import genai
    from google.genai import types

    prompt_template = Path("src/prompt.txt").read_text(encoding="utf-8")
    client = genai.Client(api_key=api_key)

    def _call(extra_error: str = "") -> str:
        contents = f"{prompt_template}\n\nSource file: {source_file}\nNotice:\n{text}"
        if extra_error:
            _log_event("warning", input_id, "reason=invalid_json_retry_once")
            contents += f"\n\nPrevious JSON failed validation:\n{extra_error}\nFix and return valid JSON."

        max_tries = 3
        for attempt in range(1, max_tries + 1):
            try:
                resp = client.models.generate_content(
                    model=model_name,
                    contents=contents,
                    config=types.GenerateContentConfig(
                        response_mime_type="application/json",
                        response_schema=NoticeExtraction,
                        temperature=0.0,
                    ),
                )
                usage = getattr(resp, "usage_metadata", None)
                if usage is not None:
                    in_tok = getattr(usage, "prompt_token_count", 0) or 0
                    out_tok = getattr(usage, "candidates_token_count", 0) or 0
                    cached_tok = getattr(usage, "cached_content_token_count", 0) or 0
                    _log_event(
                        "usage",
                        input_id,
                        f"model={model_name} input_tokens={in_tok} output_tokens={out_tok} cached_tokens={cached_tok}",
                    )

                return resp.text or ""
            except Exception as exc:
                msg = str(exc).lower()
                is_timeout = isinstance(exc, TimeoutError) or "timeout" in msg or "timed out" in msg
                is_429 = "429" in msg or "resource_exhausted" in msg or "too many requests" in msg
                if (is_timeout or is_429) and attempt < max_tries:
                    retry_after = _get_retry_after(exc)
                    if retry_after is not None:
                        delay = retry_after
                        wait_type = f"retry_after={delay:.2f}s"
                    else:
                        jitter = random.uniform(0.0, 0.5)
                        delay = (2 ** (attempt - 1)) + jitter
                        wait_type = f"backoff_jitter={delay:.2f}s"
                    reason = "429" if is_429 else "timeout"
                    _log_event("warning", input_id, f"reason={reason} attempt={attempt}/{max_tries} {wait_type}")
                    time.sleep(delay)
                    continue
                _log_event("end", input_id, f"status=failed reason={type(exc).__name__} attempt={attempt}/{max_tries}")
                raise

    result = validate_or_retry(_call(), source_file=source_file, retry_fn=lambda err: _call(err))
    if not result.get("company_name") and "company_name_missing" not in result["flags"]:
        result["flags"].append("company_name_missing")

    # Logging the final outcome right before returning
    status = "rejected" if "shape_invalid" in result.get("flags", []) else "ok"
    _log_event("end", input_id, f"status={status} flags={','.join(result.get('flags', []))}")
    return result


def extract_cgpa(text: str) -> float | None:
    patterns = [
        r"(?i)(?:min(?:imum)?\s*)?cgpa\s*[:\-]?\s*(\d+(?:\.\d{1,2})?)",
        r"(?i)(\d+(?:\.\d{1,2})?)\s*cgpa",
    ]
    for pattern in patterns:
        match = re.search(pattern, text)
        if match:
            return float(match.group(1))
    return None


def input_hash(source_file: str, content: str) -> str:
    """Short fingerprint of source + content to skip already-processed inputs."""
    return hashlib.sha256(f"{source_file}\n{content}".encode("utf-8")).hexdigest()[:16]


def run_batch(items: list[tuple[str, str]], seen: set[str] | None = None) -> tuple[list[dict[str, Any]], set[str]]:
    """Process each (source_file, text) only once using input_hash."""
    seen = set() if seen is None else seen
    results: list[dict[str, Any]] = []
    for source_file, text in items:
        h = input_hash(source_file, text)
        if h in seen:
            continue
        seen.add(h)
        results.append(extract_notice(text, source_file))
    return results, seen
