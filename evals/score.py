import json, time
from pathlib import Path
from src.extract import read_notice, extract_notice

cases = [json.loads(line) for line in Path("evals/cases.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
fields = list(cases[0]["expected"].keys())
hits = {f: 0 for f in fields}

for c in cases:
    out = {}
    for attempt in range(3):
        try:
            out = extract_notice(read_notice(c["input_file"]), c["input_file"])
            break
        except Exception as e:
            if "503" in str(e) and attempt < 2:
                time.sleep(3)
                continue
            print(f"ERROR on {c['id']}: {e}")
    for f in fields:
        if out.get(f) == c["expected"][f]:
            hits[f] += 1

print(f"n = {len(cases)}")
for f in fields:
    print(f"{f}: {hits[f]}/{len(cases)}")
