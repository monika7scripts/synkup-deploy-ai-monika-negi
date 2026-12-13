import json
import os
from pathlib import Path
from dotenv import load_dotenv
from google import genai

load_dotenv()

api_key = os.getenv("API_KEY")
if not api_key:
    raise ValueError("Missing API_KEY in .env")

client = genai.Client(api_key=api_key)

INPUT_FILES = [
    "01-inputs/input_1.txt",
    "01-inputs/input_2.txt",
    "01-inputs/input_3.txt",
]

# Naive v0 prompt (no strict schema, asks for fields that may not exist)
PROMPT_TEMPLATE = """Extract the placement notice details from the text below into a JSON object with these keys:
company_name, job_title, location, ctc_lpa, stipend, eligibility, deadline_date, apply_link.
Return ONLY valid JSON.

Text:
{text}
"""

# Gemini 2.5 Flash pricing in INR (approx $0.15/1M in, $0.60/1M out @ ₹85/$)
INR_PER_IN_TOKEN = (0.15 / 1_000_000) * 85
INR_PER_OUT_TOKEN = (0.60 / 1_000_000) * 85

results = []

for file_path in INPUT_FILES:
    text = Path(file_path).read_text(encoding="utf-8")
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=PROMPT_TEMPLATE.format(text=text),
    )

    usage = response.usage_metadata
    tokens_in = usage.prompt_token_count or 0
    tokens_out = usage.candidates_token_count or 0
    cost_inr = round((tokens_in * INR_PER_IN_TOKEN) + (tokens_out * INR_PER_OUT_TOKEN), 6)

    record = {
        "file": file_path,
        "tokens_in": tokens_in,
        "tokens_out": tokens_out,
        "cost_inr": cost_inr,
        "raw_output": response.text,
    }
    results.append(record)
    print(f"{file_path} -> in: {tokens_in}, out: {tokens_out}, cost: ₹{cost_inr:.6f}")
    print(response.text)
    print("-" * 50)

Path("outputs").mkdir(exist_ok=True)
Path("outputs/v0_raw.json").write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
print("Saved raw output to outputs/v0_raw.json")