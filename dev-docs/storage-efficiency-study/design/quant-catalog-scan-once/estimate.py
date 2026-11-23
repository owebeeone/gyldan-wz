"""Combine the measurements into before/after estimates for catalog-scan-once.

Inputs (all produced in this folder, logging off unless noted):
  results/inject_{k1,h12,k10k}.json  in-situ d(begin)/d(file) with unrelated files injected
  results/scan_cost_native.json       in-process Catalog::scan via Catalog.databases()
  results/scan_replica.json           ctypes replica of the scan's Win32 calls
  results/sweep_s64k.json             begin vs N with 64 KiB segments (capacity ~0)
  results/trace_*.json                debug-log traces: scans per begin/open, opens in commit
  empirical results/g_hist_k1_c4000_sdefault.json  begin vs N, 4 MiB segments (measured
                                      by the earlier empirical agent)
Model: scans per writer begin = N+3 (traced), per database open = 2N+6 (traced).
       Per-scan cost s(F) = c0 + c1*F, F = header files in the .gyldan folder.
Variant A (SegmentFiles::open scans once; before_write keeps catalog.inspect): 2 scans/begin,
       open: 2N+6 -> 4.
Variant B (A + skip inspect for an admitted, current unit): 1 scan/begin.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
EMP = os.path.join(os.path.dirname(os.path.dirname(HERE)), "empirical", "results")


def load(name):
    with open(os.path.join(HERE, "results", name)) as f:
        return json.load(f)


def solve(A, y):
    # least squares via normal equations (small systems)
    n = len(A[0])
    M = [[sum(r[i] * r[j] for r in A) for j in range(n)] for i in range(n)]
    v = [sum(r[i] * yy for r, yy in zip(A, y)) for i in range(n)]
    for i in range(n):
        p = max(range(i, n), key=lambda k: abs(M[k][i]))
        M[i], M[p] = M[p], M[i]
        v[i], v[p] = v[p], v[i]
        for k in range(i + 1, n):
            f = M[k][i] / M[i][i]
            for j in range(i, n):
                M[k][j] -= f * M[i][j]
            v[k] -= f * v[i]
    x = [0.0] * n
    for i in reversed(range(n)):
        x[i] = (v[i] - sum(M[i][j] * x[j] for j in range(i + 1, n))) / M[i][i]
    return x


def main():
    out = {}
    # --- per-scan cost models -------------------------------------------------
    inj = {k: load(f"inject_{k}.json")["summary"] for k in ("k1", "h12", "k10k")}
    marg = []
    for k, rows in inj.items():
        for r in rows[1:]:
            marg.append(r["d_begin_per_file_per_scan_us"])
    c1_hi = sum(marg) / len(marg) / 1e3  # ms per file per scan, in situ (upper)
    native = load("scan_cost_native.json")["folders"]
    replica = load("scan_replica.json")["folders"]
    # Low model: matches the in-process native scan and the Win32 replica at F=3..16
    # (s(3)~0.16-0.17 ms, s(14)~0.79-1.0 ms, s(16)~0.86-0.89 ms). High model: in-situ
    # injected-file marginal (69-96 us per file per scan) plus ~50 us fixed per scan.
    models = {"low": (0.02, 0.055), "high": (0.05, round(c1_hi, 4))}
    out["scan_cost_model"] = {
        "low": {"c0_ms": models["low"][0], "c1_ms_per_file": models["low"][1],
                "check_native_db_open_ms": {r["F"]: round(r["scan_us_db_open"] / 1e3, 3) for r in native},
                "check_replica_ms": {r["F"]: round(r["scan_us"] / 1e3, 3) for r in replica}},
        "high": {"c0_ms": models["high"][0], "c1_ms_per_file": models["high"][1],
                 "in_situ_marginals_us": marg},
        "note": "per-file cost rises at F~60 in this environment (native s(59..60)=6-11.6 ms, "
                "listing of one 63-entry folder 3.8 ms), so the linear models understate large F",
    }

    def s(F, m):
        c0, c1 = models[m]
        return c0 + c1 * F

    # --- 64 KiB sweep fit: begin = a + b*N + g*(N+3)*(N+2) -----------------------
    sw = load("sweep_s64k.json")["by_N"]
    A = [[1, r["N"], (r["N"] + 3) * (r["N"] + 2)] for r in sw]
    y = [r["begin_ms_median"] for r in sw]
    a, b, g = solve(A, y)
    out["sweep_64KiB_fit"] = {"a_ms": a, "b_ms_per_segment": b, "g_ms_per_file_per_scan": g,
                              "note": "g is the in-situ per-file-per-scan cost implied by the begin growth"}
    # --- scenarios ---------------------------------------------------------------
    scen = []
    ghist = json.load(open(os.path.join(EMP, "g_hist_k1_c4000_sdefault.json")))
    cases = [
        ("one-property commit, 1 instance, fresh (N=1, F=3)", 1, 3, inj["k1"][0]["begin_ms"], inj["k1"][0]["commit_ms"], inj["k1"][0]["open_ms"]),
        ("one-property commit, 1 instance after 4,000 commits (N=12, F=14)", 12, 14, inj["h12"][0]["begin_ms"], inj["h12"][0]["commit_ms"], inj["h12"][0]["open_ms"]),
        ("one-property commit, 10k instances (N=14, F=16)", 14, 16, inj["k10k"][0]["begin_ms"], inj["k10k"][0]["commit_ms"], inj["k10k"][0]["open_ms"]),
    ]
    for name, N, F, begin, commit, open_ms in cases:
        row = {"case": name, "N": N, "F": F, "begin_before_ms": begin, "commit_ms_unchanged": commit,
               "open_before_ms": open_ms}
        for m in ("low", "high"):
            sc = s(F, m)
            row[f"scan_ms_{m}"] = sc
            row[f"scans_in_begin_ms_{m}"] = (N + 3) * sc
            row[f"saving_A_ms_{m}"] = (N + 1) * sc
            row[f"saving_B_ms_{m}"] = (N + 2) * sc
            row[f"open_saving_A_ms_{m}"] = (2 * N + 2) * sc
        row["begin_after_A_ms"] = [begin - row["saving_A_ms_high"], begin - row["saving_A_ms_low"]]
        row["begin_after_B_ms"] = [begin - row["saving_B_ms_high"], begin - row["saving_B_ms_low"]]
        row["txn_before_ms"] = begin + commit
        row["txn_saving_pct_A"] = [100 * row["saving_A_ms_low"] / (begin + commit), 100 * row["saving_A_ms_high"] / (begin + commit)]
        row["open_after_A_ms"] = [open_ms - row["open_saving_A_ms_high"], open_ms - row["open_saving_A_ms_low"]]
        scen.append(row)
    out["scenarios"] = scen
    # --- long run: 4,000 one-property commits on one instance (g_hist buckets) -------
    tot_begin = tot_commit = 0.0
    save = {"low": 0.0, "high": 0.0}
    for r in ghist:
        n = 250
        N = r["segments"]
        F = N + 2
        tot_begin += n * r["begin_ms_median"]
        tot_commit += n * r["commit_ms_median"]
        for m in save:
            save[m] += n * (N + 1) * s(F, m)
    out["long_run_4000_commits"] = {
        "sum_begin_s_before": tot_begin / 1e3, "sum_commit_s": tot_commit / 1e3,
        "saving_A_s": [save["low"] / 1e3, save["high"] / 1e3],
        "saving_pct_of_begin": [100 * save["low"] / tot_begin, 100 * save["high"] / tot_begin],
        "saving_pct_of_begin_plus_commit": [100 * save["low"] / (tot_begin + tot_commit), 100 * save["high"] / (tot_begin + tot_commit)],
        "last_bucket": {"N": ghist[-1]["segments"], "begin_ms": ghist[-1]["begin_ms_median"],
                        "saving_A_ms": [(ghist[-1]["segments"] + 1) * s(ghist[-1]["segments"] + 2, m) for m in ("low", "high")]},
    }
    # --- projection: scans are O(N*F) today, O(F) after ------------------------------
    proj = []
    for N in (25, 50, 100, 250):
        F = N + 2
        proj.append({"N": N, "data_GiB_at_4MiB": N * 4 / 1024,
                     "scan_ms_per_begin_before": [(N + 3) * s(F, "low"), (N + 3) * s(F, "high")],
                     "scan_ms_per_begin_after_A": [2 * s(F, "low"), 2 * s(F, "high")],
                     "scan_ms_per_open_before": [(2 * N + 6) * s(F, "low"), (2 * N + 6) * s(F, "high")],
                     "scan_ms_per_open_after_A": [4 * s(F, "low"), 4 * s(F, "high")]})
    out["projection_linear_cost_model"] = proj
    with open(os.path.join(HERE, "results", "estimate.json"), "w") as f:
        json.dump(out, f, indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
