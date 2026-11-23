"""Least-squares fit open_ms = a + b*used_MiB + c*generations (ro and rw), from m_open.json
(this study's re-measurement on copies) and the empirical agent's run_e2.log numbers."""
import json, os, statistics
HERE = os.path.dirname(os.path.abspath(__file__))
m = json.load(open(os.path.join(HERE, "m_open.json")))["open"]

def solve(rows):
    # normal equations for 3 params
    import itertools
    X = [[1.0, r[0], r[1]] for r in rows]; y = [r[2] for r in rows]
    A = [[sum(X[k][i] * X[k][j] for k in range(len(X))) for j in range(3)] for i in range(3)]
    b = [sum(X[k][i] * y[k] for k in range(len(X))) for i in range(3)]
    # gaussian elimination
    for i in range(3):
        p = max(range(i, 3), key=lambda r: abs(A[r][i])); A[i], A[p] = A[p], A[i]; b[i], b[p] = b[p], b[i]
        for r in range(i + 1, 3):
            f = A[r][i] / A[i][i]
            for c in range(i, 3): A[r][c] -= f * A[i][c]
            b[r] -= f * b[i]
    x = [0, 0, 0]
    for i in (2, 1, 0):
        x[i] = (b[i] - sum(A[i][c] * x[c] for c in range(i + 1, 3))) / A[i][i]
    pred = [x[0] + x[1] * r[0] + x[2] * r[1] for r in rows]
    return x, [round(p - yy, 1) for p, yy in zip(pred, y)]

out = {}
for mode in ("ro_ms", "rw_ms"):
    rows = [(v["used_mib"], v["gens"], statistics.median(v[mode])) for v in m.values()]
    x, resid = solve(rows)
    out["this_run_" + mode] = {"a_ms": x[0], "b_ms_per_MiB": x[1], "c_us_per_gen": x[2] * 1e3,
                               "residuals_ms": resid, "points": rows}
# empirical agent's run_e2.log (ro single run, rw mean of 2) - used MiB / gens from layout
emp = {"c_k1": (2.08, 205, 10.3, (15.3 + 13.2) / 2), "f_k1000": (7.1, 138, 16.4, (49.1 + 23.5) / 2),
       "g4000": (46.6, 4005, 298.7, (340.8 + 354.1) / 2), "g3000": (34.6, 3005, 203.7, (251.6 + 234.9) / 2),
       "f_k10000": (62.9, 174, 108.0, (164.0 + 170.8) / 2), "p50": (51.5, 208, 77.0, (122.7 + 126.2) / 2)}
for i, mode in ((2, "ro"), (3, "rw")):
    rows = [(v[0], v[1], v[i]) for v in emp.values()]
    x, resid = solve(rows)
    out["empirical_" + mode] = {"a_ms": x[0], "b_ms_per_MiB": x[1], "c_us_per_gen": x[2] * 1e3,
                                "residuals_ms": resid}
print(json.dumps(out, indent=1))
json.dump(out, open(os.path.join(HERE, "results", "open_fit.json"), "w"), indent=1)
