"""Fit per-lookup costs from m_decompose results, validate a lookup-count model on composite calls
(m_composite), and compute before/after for the identity-and-view-caches candidate.

Run with a Python that has numpy (system python, not the venv). Pure arithmetic over results/*.json
plus measured commit-loop splits from the empirical run (c_*.json).

Lookup kinds (one B+ point lookup each, through UnitStorage::View, storage.h:304-370):
  Lf  InternForward find, hit (find_uuid / find_name)         model_layout.h:186-195
  Lfm InternForward find, miss (name never interned)
  Li  Index get, hit (instance row 2/id, slot row 3/...)      model_layout.h:238-252, 414-419
  Lim Index get, miss
  Lr  InternReverse find + key bytes (uuid()/name())          model_layout.h:212-228, storage.h:315-328
  Ls  Index lower_bound for a prefix scan; row = one scanned row (cursor step + Blob read)
X = per-API-call overhead incl. Handle::current() capture (get_version, database.h:1188-1191, 1347);
Xs = the same on a fixed (snapshot) handle: no capture, only a View copy.

AFTER (candidate): intern cache UUID/name <-> InternId valid for id < view.next_intern removes every
Lf and Lr hit once warm (a miss still probes the tree); the per-view concept_of memo makes repeat
concept_of(x) on one View free; view reuse makes X -> Xs; EPS = cache probe cost (estimate).
"""
import json
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "results")
EMP = os.path.join(HERE, "..", "..", "empirical", "results")
EPS_PROBE = 0.1  # us per hash/array probe incl. next_intern compare (estimate, not measured)

DBS = {  # label: (props per concept P, instances)
    "c_k1_p1_same_number_one": 1,
    "f_k100": 2,
    "c_k1000_p50_randprop_number_batch": 50,
    "f_k10000": 2,
    "g_hist_k1_c4000_sdefault": 1,
}


def load(name):
    p = os.path.join(RES, name)
    return json.load(open(p)) if os.path.exists(p) else None


def fit_units(m):
    X = m["get_version_live"]
    A = [[1, 0, 1, 0, 1], [3, 0, 2, 0, 1], [2, 1, 1, 0, 1], [3, 0, 1, 1, 1], [1, 0, 0, 1, 0],
         [0, 1, 0, 0, 0]]
    b = [m["concept_of_live"] - X, m["try_get_live"] - X, m["try_get_absent_name"] - X,
         m["try_get_keyed_miss"] - X, m["store_present_name"] - X, m["store_absent_name"] - X]
    sol, *_ = np.linalg.lstsq(np.array(A, float), np.array(b), rcond=None)
    pred = np.array(A) @ sol
    u = dict(zip(["Lf", "Lfm", "Li", "Lim", "Lr"], [float(v) for v in sol]))
    u["X"] = X
    u["Xs"] = m["get_version_snap"]
    u["fit_max_rel_err"] = float(max(abs(pred - np.array(b)) / np.array(b)))
    return u


# ---- lookup-count algebra: a cost is a dict kind -> count -------------------------------------
def add(*terms):
    out = {}
    for t in terms:
        for k, v in t.items():
            out[k] = out.get(k, 0) + v
    return out


def mul(n, t):
    return {k: n * v for k, v in t.items()}


def cost(t, u):
    return sum(u[k] * v for k, v in t.items())


L = lambda k, n=1: {k: n}  # noqa: E731

# BEFORE (code as it is): every call re-resolves.
CO = add(L("Lf"), L("Li"), L("Lr"))                                # concept_of
TGp = lambda ref=False: add(CO, L("Lf", 2), L("Li"), L("Lr") if ref else {})  # noqa: E731
TGa = add(CO, L("Lf", 2), L("Lim"))                                # name interned, slot absent
KEYSa = add(CO, L("Lf"), L("Lfm"))                                 # name never interned
KEYSp = lambda n, refs=0: add(CO, L("Lf", 2), L("Ls"), mul(n, add(L("row"), L("Lr", 2))),  # noqa: E731
                              L("Lr", refs))


def DR(P):  # schema::detail::definition_refs for a concept without extends (schema.h:334-352)
    return add(CO, KEYSa, KEYSp(P, P), mul(P, add(TGp(True), CO)))


DEF = add(mul(2, TGp()), mul(7, TGa))                              # detail::definition, 9 try_gets


def before_ops(P):
    return {
        "concept_of": add(L("X"), CO),
        "try_get": add(L("X"), TGp()),
        "keys_inst_p0": add(L("X"), KEYSp(1)),
        "keys_concept_properties": add(L("X"), KEYSp(P, P)),
        "keys_concept_extends": add(L("X"), KEYSa),
        "try_get_concept_properties_ref": add(L("X"), TGp(True)),
        "try_get_propdef_type": add(L("X"), TGp()),
        "try_get_propdef_python_name": add(L("X"), TGa),
        "concept_name": add(L("X"), CO, TGp()),
        "property_definition": add(L("X"), DR(P), DEF),
        "definitions_all": add(L("X"), DR(P), mul(P, DEF)),
        "instance_reading": add(L("X"), CO, DR(P), DEF, TGp()),
        "read_record": add(L("X"), CO, CO, TGp(), DR(P), mul(P, DEF), mul(P, add(TGp(), KEYSp(1)))),
    }


# AFTER: intern cache warm, per-view concept memo. Each composite runs on ONE View
# (reading: local view; read_record: ReadCapture), so concept_of costs Li once per distinct subject.
def after_ops(P, X="X"):
    e = lambda n: L("EPS", n)  # noqa: E731
    return {
        "concept_of": add(L(X), L("Li"), e(1)),
        "try_get": add(L(X), L("Li", 2), e(3)),
        "keys_inst_p0": add(L(X), L("Li"), L("Ls"), L("row"), e(3)),
        "keys_concept_properties": add(L(X), L("Li"), L("Ls"), mul(P, L("row")), e(3 + 3 * P)),
        "keys_concept_extends": add(L(X), L("Li"), L("Lfm"), e(2)),
        "try_get_concept_properties_ref": add(L(X), L("Li", 2), e(4)),
        "try_get_propdef_type": add(L(X), L("Li", 2), e(3)),
        "try_get_propdef_python_name": add(L(X), L("Li"), L("Lim"), e(3)),
        "concept_name": add(L(X), L("Li", 2), e(4)),
        # distinct concept_of subjects: concept + P definitions (+ instance)
        "property_definition": add(L(X), L("Li", 1 + P), L("Lfm"), L("Ls"), mul(P, L("row")),
                                   L("Li", P), L("Li", 2), L("Lim", 7), e(20 + 6 * P)),
        "definitions_all": add(L(X), L("Li", 1 + P), L("Lfm"), L("Ls"), mul(P, L("row")),
                               L("Li", P), mul(P, add(L("Li", 2), L("Lim", 7))), e(20 + 25 * P)),
        "instance_reading": add(L(X), L("Li", 2 + P), L("Lfm"), L("Ls"), mul(P, L("row")),
                                L("Li", P), L("Li", 2), L("Lim", 7), L("Li"), e(25 + 6 * P)),
        "read_record": add(L(X), L("Li", 2 + P), L("Li"), L("Lfm"), L("Ls"), mul(P, L("row")),
                           L("Li", P), mul(P, add(L("Li", 2), L("Lim", 7))),
                           mul(P, add(L("Li"), L("Ls"), L("row"))), e(25 + 30 * P)),
    }


def fit_scan(u, comp, P):
    """Ls and row from keys_inst_p0 (1 row) and keys_concept_properties (P rows, refs)."""
    m = comp["min_us"]
    base1 = cost(add(L("X"), CO, L("Lf", 2), L("Lr", 2)), u)
    a = m["keys_inst_p0"] - base1  # = Ls + row
    if P >= 2:
        baseP = cost(add(L("X"), CO, L("Lf", 2), L("Lr", 3 * P)), u)
        b = m["keys_concept_properties"] - baseP  # = Ls + P row
        row = (b - a) / (P - 1)
        Ls = a - row
    else:
        Ls, row = None, None
    return Ls, row, a


def main():
    out = {"eps_probe_us": EPS_PROBE, "dbs": {}}
    scan_ratio = []
    units = {}
    for lab, P in DBS.items():
        dec = load(f"decompose_{lab}.json")
        comp = load(f"composite_{lab}.json")
        u = fit_units(dec["min_us"])
        u["EPS"] = EPS_PROBE
        Ls = row = None
        if comp:
            Ls, row, a = fit_scan(u, comp, P)
            u["_Ls_plus_row"] = a
            if Ls is not None and Ls > 0 and row > 0:
                scan_ratio.append(row / (Ls + row))
        units[lab] = (u, Ls, row, P, dec, comp)
    ratio = float(np.mean(scan_ratio)) if scan_ratio else 0.4
    out["scan_row_share_of_Ls_plus_row"] = ratio
    for lab, (u, Ls, row, P, dec, comp) in units.items():
        if Ls is None or Ls <= 0 or row is None or row <= 0:
            a = u.get("_Ls_plus_row", u["Li"] * 1.5)
            row, Ls = ratio * a, (1 - ratio) * a
        u["Ls"], u["row"] = Ls, row
        d = {"P": P, "instances": dec["instances"],
             "unit_costs_us": {k: round(v, 2) for k, v in u.items() if not k.startswith("_")}}
        m = dec["min_us"]
        # primitives
        tg_before = m["try_get_live"]
        tg_warm = cost(after_ops(P)["try_get"], u)
        tg_warm_reuse = cost(after_ops(P, "Xs")["try_get"], u)
        tg_cold = tg_warm + u["Lf"]  # first touch of this instance: one forward-tree probe
        co_before = m["concept_of_live"]
        co_warm = cost(after_ops(P)["concept_of"], u)
        co_memo_reuse = u["Xs"] + u["EPS"]
        intern_share = (3 * u["Lf"] + u["Lr"]) / (tg_before - u["X"])
        d["try_get"] = {"before_us": tg_before, "after_warm_us": tg_warm,
                        "after_warm_with_view_reuse_us": tg_warm_reuse,
                        "after_cold_first_touch_us": tg_cold,
                        "speedup_warm": tg_before / tg_warm, "speedup_cold": tg_before / tg_cold,
                        "intern_share_of_lookup_time": intern_share,
                        "lookups_before": 6, "lookups_after_warm": 2, "lookups_after_cold": 3}
        d["concept_of"] = {"before_us": co_before, "after_warm_us": co_warm,
                           "after_memo_hit_reused_view_us": co_memo_reuse,
                           "speedup_warm": co_before / co_warm}
        d["capture_us"] = {"live_minus_snapshot": u["X"] - u["Xs"], "X": u["X"], "Xs": u["Xs"]}
        if comp:
            cm = comp["min_us"]
            bops, aops = before_ops(P), after_ops(P)
            rows = {}
            for k in bops:
                if k not in cm:
                    continue
                pb = cost(bops[k], u)
                pa = cost(aops[k], u)
                n_before = sum(v for kk, v in bops[k].items() if kk in ("Lf", "Lfm", "Li", "Lim", "Lr", "Ls"))
                n_after = sum(v for kk, v in aops[k].items() if kk in ("Lf", "Lfm", "Li", "Lim", "Lr", "Ls"))
                # after estimate scaled to the measured value: measured * (pa/pb)
                u1 = dict(u, Lf=u["EPS"], Lr=u["EPS"])
                p1 = cost(bops[k], u1)
                rows[k] = {"measured_before_us": cm[k], "model_before_us": pb,
                           "model_after_intern_cache_only_us": p1,
                           "speedup_intern_cache_only": pb / p1,
                           "model_fit": pb / cm[k], "model_after_us": pa,
                           "after_scaled_to_measured_us": cm[k] * pa / pb,
                           "speedup": pb / pa, "lookups_before": n_before, "lookups_after": n_after}
            d["composite"] = rows
        # query per candidate (one-leaf equality, linear scan; query.h:284-299, model_view.h:320-338)
        n = dec["instances"]
        if n >= 100:
            fixed_us = units["c_k1_p1_same_number_one"][4]["find_equals_per_candidate_us"]
            per_meas = (dec["find_equals_per_candidate_us"] * n - fixed_us) / n
            dedup = 0.3e-3 * n / 2  # us; 0.3 ns/compare (sibling dedup_bench, n/2 compares avg)
            core_b = add(L("row"), L("Li"), L("Lr", 2), CO, TGp())
            core_a_warm = add(L("row"), L("Li", 3), L("EPS", 4))
            core_a_cold = add(core_a_warm, L("Lr"))
            other = per_meas - cost(core_b, u) - dedup
            pb = per_meas
            pa_w = cost(core_a_warm, u) + dedup + max(other, 0)
            pa_c = cost(core_a_cold, u) + dedup + max(other, 0)
            d["find_per_candidate"] = {"measured_us": per_meas, "model_lookup_part_before_us": cost(core_b, u),
                                       "unexplained_other_us": other, "dedup_us": dedup,
                                       "after_warm_us": pa_w, "after_cold_us": pa_c,
                                       "speedup_warm": pb / pa_w, "speedup_cold": pb / pa_c,
                                       "lookups_before": 12, "lookups_after_warm": 3,
                                       "lookups_after_cold": 4}
        out["dbs"][lab] = d

    # ---- one-property commit loop (begin / set / commit), measured by the empirical run ---------
    commit = {}
    for lab, src, ulab in (("1_instance", "c_k1_p1_same_number_one.json", "c_k1_p1_same_number_one"),
                           ("10k_instances", "c_k10000_p1_random_number_batch.json", "f_k10000")):
        e = json.load(open(os.path.join(EMP, src)))
        u = units[ulab][0]
        P = 1
        # Transaction::set cold path (transaction.h:77-112, 374-387; schema.h:433-470): per-txn
        # concept and schema-slot memos already exist, so each distinct read happens once.
        set_b = add(mul(2 + P, CO), L("Lf"), L("Lfm"), L("Lf", 2), L("Ls"), mul(P, add(L("row"), L("Lr", 3))),
                    mul(P, add(L("Lf", 2), L("Li"), L("Lr"))), mul(2, add(L("Lf", 2), L("Li"))),
                    mul(7, add(L("Lf", 2), L("Lim"))), L("Lf", 2), L("Li"))
        set_a = add(L("Li", 2 + P), L("Lfm"), L("Ls"), mul(P, L("row")), L("Li", P), L("Li", 2),
                    L("Lim", 7), L("Li"), L("EPS", 30))
        sb, sa = cost(set_b, u), cost(set_a, u)
        begin, setm, com = e["begin_ms"]["median"], e["set_ms"]["median"], e["commit_ms"]["median"]
        loop = begin + setm + com
        saving_ms = (sb - sa) / 1e3
        commit[lab] = {"measured_begin_ms": begin, "measured_set_ms": setm, "measured_commit_ms": com,
                       "loop_ms": loop, "model_set_lookups_ms": sb / 1e3, "model_set_after_ms": sa / 1e3,
                       "set_model_fit": (sb / 1e3) / setm, "saving_ms": saving_ms,
                       "loop_after_ms": loop - saving_ms, "loop_saving_pct": 100 * saving_ms / loop,
                       "unit_costs_from": ulab}
    out["one_property_commit_loop"] = commit

    # ---- open: hydrate walks every generation (database.h:209-322); descriptor decode does 3 uuid/
    # name resolutions with stable ids (database, unit, label; unit_metadata.h:505-529) + 1 attempt.
    op = load("open.json")
    if op:
        labs = list(op)
        A = np.array([[1, op[k]["segments"], op[k]["change"]] for k in labs], float)
        b = np.array([op[k]["open_ms_min"] for k in labs])
        sol, *_ = np.linalg.lstsq(A, b, rcond=None)
        per_gen_us = sol[2] * 1e3
        res = {"fit_open_ms": {"a": sol[0], "per_segment_ms": sol[1], "per_generation_us": per_gen_us},
               "fit_residual_ms": {k: float(v) for k, v in zip(labs, A @ sol - b)}}
        for lab in ("c_k1_p1_same_number_one", "f_k10000", "g_hist_k1_c4000_sdefault"):
            u = units[lab][0]
            gens = op[lab]["change"]
            model_gen = 2 * u["Li"] + 4 * u["Lr"]
            lo = units["c_k1_p1_same_number_one"][0]["Lr"]
            save_gen = 3 * (u["Lr"] if lab != "g_hist_k1_c4000_sdefault" else 0.5 * (lo + u["Lr"])) - 3 * EPS_PROBE
            save_lo, save_hi = 3 * min(lo, u["Lr"]) - 3 * EPS_PROBE, 3 * u["Lr"] - 3 * EPS_PROBE
            res[lab] = {"open_ms_min": op[lab]["open_ms_min"], "generations": gens,
                        "model_lookup_us_per_generation": model_gen,
                        "saving_us_per_generation": save_gen,
                        "open_saving_ms": gens * save_gen / 1e3,
                        "open_after_ms": op[lab]["open_ms_min"] - gens * save_gen / 1e3,
                        "open_saving_pct": 100 * gens * save_gen / 1e3 / op[lab]["open_ms_min"],
                        "open_saving_ms_range": [gens * save_lo / 1e3, gens * save_hi / 1e3]}
        sl = load("open_slope.json")
        if sl:
            res["measured_slope_us_per_generation_1file"] = sl["slope_us_per_generation"]
        out["open"] = res

    crc = load("crc_bench.json")
    if crc:
        out["root_head_decode"] = {"measured_crc32c_248B_ns": crc["crc32c_248B_ns"],
                                   "per_publication_load_crc_ns": crc["per_head_pair_ns"],
                                   "note": "2 heads x CRC per Publication::load; plus 64 word loads"}
    with open(os.path.join(RES, "fit.json"), "w") as f:
        json.dump(out, f, indent=1, default=float)
    # ---- print summary ---------------------------------------------------------------------
    print("row share of (Ls+row):", round(ratio, 2))
    for lab, d in out["dbs"].items():
        u = d["unit_costs_us"]
        print(f"\n== {lab} (P={d['P']}, n={d['instances']})  units:", {k: u[k] for k in
              ("X", "Xs", "Lf", "Lfm", "Li", "Lim", "Lr", "Ls", "row", "fit_max_rel_err")})
        t = d["try_get"]
        print(f"  try_get   before {t['before_us']:7.1f}  warm {t['after_warm_us']:6.1f} (x{t['speedup_warm']:.2f})"
              f"  +reuse {t['after_warm_with_view_reuse_us']:6.1f}  cold {t['after_cold_first_touch_us']:6.1f}"
              f" (x{t['speedup_cold']:.2f})  intern share {100 * t['intern_share_of_lookup_time']:.0f}%")
        c = d["concept_of"]
        print(f"  concept_of before {c['before_us']:6.1f} warm {c['after_warm_us']:6.1f} (x{c['speedup_warm']:.2f})"
              f" memo+reuse {c['after_memo_hit_reused_view_us']:.2f}")
        for k, r in d.get("composite", {}).items():
            print(f"  {k:31s} meas {r['measured_before_us']:9.1f} model {r['model_before_us']:9.1f}"
                  f" fit {r['model_fit']:.2f} icache-only x{r['speedup_intern_cache_only']:.2f}  after {r['after_scaled_to_measured_us']:8.1f}"
                  f" x{r['speedup']:.2f}  lookups {r['lookups_before']}->{r['lookups_after']}")
        if "find_per_candidate" in d:
            q = d["find_per_candidate"]
            print(f"  find/cand meas {q['measured_us']:.1f} lookup-model {q['model_lookup_part_before_us']:.1f}"
                  f" other {q['unexplained_other_us']:.1f} -> warm {q['after_warm_us']:.1f} (x{q['speedup_warm']:.2f})"
                  f" cold {q['after_cold_us']:.1f} (x{q['speedup_cold']:.2f})")
    print("\ncommit loop:")
    for k, v in commit.items():
        print(" ", k, {kk: round(vv, 3) if isinstance(vv, float) else vv for kk, vv in v.items()})
    if op:
        print("\nopen:", json.dumps(out["open"], indent=1, default=float))


if __name__ == "__main__":
    main()
