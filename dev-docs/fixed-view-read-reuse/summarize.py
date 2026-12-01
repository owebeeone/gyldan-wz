"""Summarize medians and pair-level percentile bootstrap intervals."""
import json
from pathlib import Path
import random
from statistics import median

pairs = [json.loads(line) for line in Path(__file__).with_name("timings.jsonl").read_text().splitlines()]
assert [pair["worker"] for pair in pairs] == list(range(12))
assert len({pair["binary_sha"] for pair in pairs}) == 1
assert all(pair["fetch_delta"] == 0 and pair["calls"] == pairs[0]["calls"] for pair in pairs)
print("Release extension SHA-256", pairs[0]["binary_sha"])
for op in ("point", "scan"):
    baseline = [median(pair["ms"]["baseline"][op]) for pair in pairs]
    optimized = [median(pair["ms"]["probe"][op]) for pair in pairs]
    gains = [100 * (1 - new / old) for old, new in zip(baseline, optimized)]
    rng = random.Random(73)
    boot = sorted(median(rng.choices(gains, k=len(gains))) for _ in range(20000))
    print(f"{op} baseline {median(baseline):.2f} ms, probe {median(optimized):.2f} ms,"
          f" paired reduction {median(gains):.2f}%, interval {boot[499]:.2f} to {boot[19499]:.2f}%,"
          f" median throughput ratio {median(old/new for old,new in zip(baseline,optimized)):.2f}")
    print("baseline native model calls", pairs[0]["calls"]["baseline"][op])
    print("probe native model calls", pairs[0]["calls"]["probe"][op])
