"""Before/after model for query-candidate-path.

Inputs (all in ./results unless noted):
  m_paired.json   per-tree point-lookup costs from paired per-instance differences
  m_robust_*.json interleaved min-of-N query phases (enumeration vs condition, fixed cost)
  m_query_*.json  first pass (quieter machine), used for python per-row overhead + fixed cost
  dedup_bench.jsonl  C++ /O2 replica of exact_instances' std::ranges::find dedup vs hash set
  ../../empirical/results/f_reads_100_1000_10000.json  the baseline numbers quoted in the task

Per candidate, single-layer root unit, committed view, no pending (the measured case):
  enumeration before = scan + IXi + IR(concept) + IR(inst)            [Layout::creations]
                       + A (concept_of in make_query_cursor) + linear-dedup share
  enumeration after  = scan + IXi + IR(inst) + hash-dedup share       [concept uuid memoised
                       per concept InternId; concept carried; no concept_of]
  condition before   = A (concept_of in try_get) + IF(inst) + IF(name) + IXs   per leaf
  condition after    = IXs                       (InternId carried, name hoisted per query)
  strict variant     = + IF per candidate (keep one InternForward probe so a damaged forward
                       intern is still detected at the same point as today)
  A = IF + IXi + IR.  IF/IXi/IR/IXs come from m_paired; scan from m_robust (E - predicted).
Ratios are applied to the f_reads baseline (fixed per-query cost is kept unchanged).
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(HERE, "results")
paired = {r["k"]: r for r in json.load(open(os.path.join(R, "m_paired.json")))}
robust = {r["k"]: r for r in json.load(open(os.path.join(R, "m_robust_100_1000_10000.json")))}
mq = {r["k"]: r for r in json.load(open(os.path.join(R, "m_query_100.json")))
      + json.load(open(os.path.join(R, "m_query_1000_10000.json")))}
bench = {}
for line in open(os.path.join(R, "dedup_bench.jsonl")):
    b = json.loads(line)
    bench[b["n"]] = b
fr = {r["k"]: r for r in json.load(open(os.path.join(
    HERE, "..", "..", "empirical", "results", "f_reads_100_1000_10000.json")))}

out = {}
for k in (100, 1000, 10000):
    p, rb, q, f = paired[k], robust[k], mq[k], fr[k]
    n = rb["n"]
    A, IF, IR, IXi, IXs = (p["A_concept_of_us"], p["IF_us"], p["IR_us"], p["IX_inst_row_us"],
                           p["IX_slot_us"])
    mn = lambda key: rb[key]["min"]
    E_meas = (mn("find1_create_ms") - mn("empty_find1_create_ms")) * 1e3 / n
    E_pred_noscan = IXi + 2 * IR + A
    scan = max(0.0, E_meas - E_pred_noscan)
    scan = min(scan, 8.0)
    dedup_lin = bench[n]["linear_find_ms"] * 1e3 / n
    dedup_hash = bench[n]["unordered_set_ms"] * 1e3 / n
    enum_before = scan + IXi + 2 * IR + A + dedup_lin
    enum_after = scan + IXi + IR + dedup_hash
    leaf_before = A + 2 * IF + IXs
    leaf_after = IXs
    c1_before = enum_before + leaf_before
    c1_after = enum_after + leaf_after
    c1_strict = c1_after + IF
    c2_before = c1_before + leaf_before
    c2_after = c1_after + leaf_after
    c2_strict = c2_after + IF
    # f_reads baseline (python level). Fixed per-query cost from m_query (same quiet session).
    F_find = q["empty_find1_total_ms"][0] if k < 10000 else q["empty_find1_create_ms"][0]
    F_io = q["empty_io_create_ms"][0]
    find_b = f["find_equals_ms"]
    var_b = find_b - F_find
    find_a = F_find + var_b * c1_after / c1_before
    find_s = F_find + var_b * c1_strict / c1_before
    row_py = (q["io_python_ms"][0] - q["io_create_ms"][0]) * 1e3 / n  # binding+python per row
    io_b = f["instances_of_ms"]
    enum_fr = (io_b - F_io) * 1e3 / n - row_py
    io_a = F_io + n * (enum_fr * enum_after / enum_before + row_py) / 1e3
    out[k] = {
        "lookup_cost_us": {"IF_intern_forward": IF, "IX_instance_row": IXi, "IR_intern_reverse": IR,
                           "IX_slot_row": IXs, "concept_of_A": A, "scan_step": scan,
                           "try_get_native": p["T_try_get_native_us"]},
        "per_candidate_us_paired_units": {
            "enumeration": [enum_before, enum_after], "one_leaf": [leaf_before, leaf_after],
            "find_1leaf": [c1_before, c1_after, c1_strict],
            "find_2leaf_any_of": [c2_before, c2_after, c2_strict],
            "speedup_1leaf": [c1_before / c1_after, c1_before / c1_strict],
            "speedup_2leaf": [c2_before / c2_after, c2_before / c2_strict],
            "dedup_share": [dedup_lin, dedup_hash]},
        "lookups_per_candidate": {"find_1leaf": [12, 3, 4], "find_2leaf": [18, 4, 5],
                                  "instances_of": [6, 2, 2]},
        "fixed_ms": {"find": F_find, "instances_of": F_io},
        "python_row_overhead_us": row_py,
        "f_reads_find_ms": {"before": find_b, "after": find_a, "after_strict": find_s,
                            "speedup": find_b / find_a, "speedup_strict": find_b / find_s},
        "f_reads_instances_of_ms": {"before": io_b, "after": io_a, "speedup": io_b / io_a},
        "m_robust_check": {"E_meas": E_meas, "E_pred_without_scan": E_pred_noscan,
                           "C1_meas": mn("find1_drain_ms") * 1e3 / n, "C1_pred": leaf_before,
                           "C2_meas": (mn("find2_drain_ms") - mn("find1_drain_ms")) * 1e3 / n},
    }
out["dedup_bench_ms"] = {n: [b["linear_find_ms"], b["unordered_set_ms"]] for n, b in bench.items()}
print(json.dumps(out, indent=1))
with open(os.path.join(R, "compute.json"), "w") as fh:
    json.dump(out, fh, indent=1)
