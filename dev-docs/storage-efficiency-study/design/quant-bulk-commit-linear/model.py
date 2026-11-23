"""Decompose measured bulk-commit times into (storage work, replays, op-log realloc)
and project the effect of bulk-commit-linear parts (a) and (b).

Inputs:
  empirical/results/b_inserts_1_10_100_1000.json, b2_one_txn_2000_250.json, b2_batch_txn_5000_250.json
  marks.json (this folder; rollover positions decoded from the databases by marks.py)
  bench/inproc_*.json (op-log reallocation cost measured inside the venv python process)
"""
import glob
import json
import math
import os
import statistics

HERE = os.path.dirname(os.path.abspath(__file__))
EMP = r"E:\projects\limbo\gyldan-wz\dev-docs\storage-efficiency-study\empirical"
OPS_PER_INSTANCE = 14      # 9 apply (4 intern + 5 put) + 5 metadata (3 intern + 2 put), 1 number property
OPS_PER_COMMIT = 8         # publication (2) + unit descriptor (3 intern + 1 put) + slack
SEG = 4_194_304
FIRST = 4096
START = 130_624            # seg-1 offset after define_schema (marks.json, gen 4)
BYTES_PER_INST = 4_785     # one-txn bulk bytes / instance (9,570,178 / 2000)

marks = json.load(open(os.path.join(HERE, "marks.json"), encoding="utf-8"))

# ---- op-log reallocation cost R(m), measured in-process ---------------------------------
R_pts = {}
for p in glob.glob(os.path.join(HERE, "bench", "inproc_*.json")):
    for row in json.load(open(p))["rows"]:
        R_pts.setdefault(row["m"], []).extend(row["exact_s"])
R_med = {m: statistics.median(v) for m, v in sorted(R_pts.items())}
R_lo = {m: min(v) for m, v in sorted(R_pts.items())}
R_hi = {m: max(v) for m, v in sorted(R_pts.items())}


def R(m, table=None):
    """Interpolate log-log between measured points; extrapolate quadratically above."""
    table = R_med if table is None else table
    ks = sorted(table)
    if m <= ks[0]:
        return table[ks[0]] * (m / ks[0]) ** 2
    for a, b in zip(ks, ks[1:]):
        if a <= m <= b:
            t = (math.log(m) - math.log(a)) / (math.log(b) - math.log(a))
            return math.exp(math.log(table[a]) + t * (math.log(table[b]) - math.log(table[a])))
    top = ks[-1]
    return table[top] * (m / top) ** 2


# ---- rollover fractions -------------------------------------------------------------------
def rollovers(n):
    total = n * BYTES_PER_INST
    out = []
    r = 1
    while True:
        boundary = r * (SEG - FIRST) - (START - FIRST)
        if boundary >= total:
            break
        out.append(boundary / total)
        r += 1
    return out  # f_r = fraction of the commit done when segment r+1 is first needed


def replays_b(fracs, first_batch):
    """Refusals that remain when a refusal prepares first_batch segments, doubling each time."""
    kept = []
    prepared_through = 1  # segment 1 exists
    batch = first_batch
    for i, f in enumerate(fracs):
        seg_needed = i + 2
        if seg_needed <= prepared_through:
            continue
        kept.append(f)
        prepared_through = seg_needed + batch - 1
        batch *= 2
    used = len(fracs) + 1
    return kept, max(0, prepared_through - used)


# ---- calibrate single-pass storage work W(n) from the one-txn measurements ----------------
one = {r["n"]: r for r in json.load(open(os.path.join(EMP, "results", "b_inserts_1_10_100_1000.json")))
       if r["mode"] == "one_txn"}
b2 = json.load(open(os.path.join(EMP, "results", "b2_one_txn_2000_250.json")))
create_us = statistics.fmean(r["us_per_create"] for r in b2 if "us_per_create" in r) * 1e-6
measured_commit = {
    100: one[100]["seconds"] - 100 * create_us,
    1000: one[1000]["seconds"] - 1000 * create_us,
    2000: b2[-1]["final_commit_s"],
}
c2000 = marks["b2_one_txn_2000_250"]["crossing"][0]["per_segment"]
decoded_fracs = {
    100: [],
    1000: [marks["b_one_txn_1000_p1"]["crossing"][0]["per_segment"]["1"]["frac_bytes"]],
    2000: [c2000["1"]["frac_bytes"], c2000["1"]["frac_bytes"] + c2000["2"]["frac_bytes"]],
}
calib = {}
for n, T in measured_commit.items():
    m = OPS_PER_INSTANCE * n + OPS_PER_COMMIT
    fr = decoded_fracs[n]
    rows = {}
    for label, table in (("median", R_med), ("lo", R_lo), ("hi", R_hi)):
        W = (T - R(m, table)) / (1 + sum(fr))
        rows[label] = {"R": R(m, table), "W": W, "W_per_inst_ms": W / n * 1e3}
    calib[n] = {"commit_s": T, "ops": m, "fracs": fr, "model_fracs": rollovers(n), **rows}

# ---- batched run: replay spike vs fraction -------------------------------------------------
batch = json.load(open(os.path.join(EMP, "results", "b2_batch_txn_5000_250.json")))
gens = {c["generation"]: c for c in marks["b2_batch_txn_5000_250"]["crossing"]}
Rb = R(OPS_PER_INSTANCE * 250 + OPS_PER_COMMIT)
spikes = []
for g, c in sorted(gens.items()):
    idx = g - 5  # generation 5 = first batch
    T = batch[idx]["commit_s"]
    neigh = statistics.fmean([batch[idx - 1]["commit_s"], batch[idx + 1]["commit_s"]])
    f = c["per_segment"][str(c["from"][0])]["frac_bytes"]
    spikes.append({"batch_end": batch[idx]["done"], "commit_s": T, "neighbours_s": neigh,
                   "extra_s": T - neigh, "frac_before_boundary": f,
                   "predicted_replay_s": f * (neigh - Rb)})
non_cross = [b["commit_s"] for i, b in enumerate(batch) if (i + 5) not in gens]

# ---- projection ----------------------------------------------------------------------------
W_per_inst = {"low": 3.5e-3, "high": 4.0e-3}   # s/instance (calibrated: ~4.0 at 1k-2k one-txn; batches 3.4-4.0)
W_10k = {"low": 4.0e-3, "high": 4.5e-3}        # batched commits reach ~4.4 ms/inst at 5k instances


def project(n, w):
    m = OPS_PER_INSTANCE * n + OPS_PER_COMMIT
    fr = rollovers(n)
    W = n * w
    k1, spare1 = replays_b(fr, 1)
    k2, spare2 = replays_b(fr, 2)
    return {"n": n, "ops": m, "rollovers": len(fr), "W_s": W, "R_s": R(m),
            "today_s": W * (1 + sum(fr)) + R(m),
            "a_only_s": W * (1 + sum(fr)) + R(m) * 0.0003,
            "b_only_first1_s": W * (1 + sum(k1)) + R(m),
            "b_only_first2_s": W * (1 + sum(k2)) + R(m),
            "a_b_first1_s": W * (1 + sum(k1)),
            "a_b_first2_s": W * (1 + sum(k2)),
            "replays_today": len(fr), "replays_b_first1": len(k1), "replays_b_first2": len(k2),
            "spare_segments_first1": spare1, "spare_segments_first2": spare2,
            "ideal_no_replay_s": W}


proj = {}
for n in (100, 250, 1000, 2000, 5000, 10000):
    table = W_10k if n >= 5000 else W_per_inst
    proj[n] = {k: project(n, w) for k, w in table.items()}

res = {"R_measured_median": R_med, "R_min": R_lo, "R_max": R_hi, "create_s_per_inst": create_us,
       "calibration": calib, "batched_spikes": spikes,
       "batched_non_crossing_commit_s": {"min": min(non_cross), "max": max(non_cross),
                                         "mean": statistics.fmean(non_cross)},
       "batched_R_per_batch_s": Rb, "projection": proj}
with open(os.path.join(HERE, "model.json"), "w") as f:
    json.dump(res, f, indent=1)

print("R(m) median:", {k: round(v, 4) for k, v in R_med.items()})
print("create s/inst", round(create_us * 1e3, 3), "ms")
for n, c in calib.items():
    print(f"calib n={n}: commit {c['commit_s']:.2f}s ops={c['ops']} fracs={[round(x, 4) for x in c['fracs']]} "
          f"model={[round(x, 4) for x in c['model_fracs']]} "
          f"R={c['median']['R']:.2f} (lo {c['lo']['R']:.2f} hi {c['hi']['R']:.2f}) "
          f"W={c['median']['W']:.2f}s -> {c['median']['W_per_inst_ms']:.2f} ms/inst "
          f"(range {c['hi']['W_per_inst_ms']:.2f}-{c['lo']['W_per_inst_ms']:.2f})")
print("batched: R per 250-batch", round(Rb, 3), "s; non-crossing commits",
      round(min(non_cross), 3), "-", round(max(non_cross), 3))
for s in spikes:
    print(f"  batch->{s['batch_end']}: {s['commit_s']:.3f}s vs {s['neighbours_s']:.3f}s extra {s['extra_s']:+.3f} "
          f"f={s['frac_before_boundary']:.3f} predicted replay {s['predicted_replay_s']:.3f}")
for n, p in proj.items():
    for k, o in p.items():
        print(f"n={n:6d} [{k:4s} {o['W_s'] / n * 1e3:.1f}ms/inst] K={o['rollovers']:2d} today={o['today_s']:8.1f}s "
              f"a={o['a_only_s']:7.1f} b1={o['b_only_first1_s']:7.1f} b2={o['b_only_first2_s']:7.1f} "
              f"a+b1={o['a_b_first1_s']:7.1f} a+b2={o['a_b_first2_s']:7.1f} ideal={o['ideal_no_replay_s']:6.1f} "
              f"R={o['R_s']:7.1f} replays {o['replays_today']}/{o['replays_b_first1']}/{o['replays_b_first2']} "
              f"spare {o['spare_segments_first1']}/{o['spare_segments_first2']}")
