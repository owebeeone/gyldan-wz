"""Summarize pair-level elapsed-time reductions; one observation per independent process."""
from pathlib import Path
from statistics import median
import json
import random

for path in sorted(Path(__file__).parent.glob("*results.jsonl")):
    pairs = [json.loads(row) for row in path.read_text(encoding="utf-8-sig").splitlines()]
    assert [pair["pair"] for pair in pairs] == list(range(12))
    for operation in ("point", "scan"):
        times = [{arm["candidate"]: median(arm["ms"][operation]) for arm in p["arms"]} for p in pairs]
        gains = [100 * (1 - t[True] / t[False]) for t in times]
        rng = random.Random(73)
        bootstrap = sorted(median(rng.choices(gains, k=len(gains))) for _ in range(20000))
        print(path.name, operation, "baseline ms", median(t[False] for t in times),
              "candidate ms", median(t[True] for t in times), "paired reduction %", median(gains),
              "95% interval", (bootstrap[499], bootstrap[19499]), "range", (min(gains), max(gains)))
