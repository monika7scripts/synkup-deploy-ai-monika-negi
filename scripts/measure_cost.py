import time
from pathlib import Path
from src.extract import extract_notice, read_notice

already_done = set()


files = sorted(Path("01-inputs").glob("*.txt")) + sorted(Path("data/dirty").glob("*.txt"))
files = [f for f in files if f.name != "garbage_image.txt" and f.name not in already_done][:10]

print(f"Running {len(files)} remaining inputs...")
for p in files:
    t0 = time.perf_counter()
    try:
        out = extract_notice(read_notice(p), str(p))
        dt = time.perf_counter() - t0
        print(f"{p} | time={dt:.2f}s | flags={out.get('flags', [])}")
    except Exception as exc:
        dt = time.perf_counter() - t0
        print(f"{p} | FAILED in {dt:.2f}s | {type(exc).__name__}: {exc}")
    time.sleep(2)
