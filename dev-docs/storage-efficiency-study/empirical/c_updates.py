"""(c)/(d) Bytes added per commit when each commit changes ONE property on ONE instance.

Usage: c_updates.py K [nprops] [commits] [target=random|same] [ptype=number|string] [load=one|batch]
  K       instances pre-loaded (in one transaction, or batches of 1000 if load=batch)
  nprops  number of properties per instance (all set at creation)
Measures per commit: journal delta (live), segment allocator delta (from generation chain),
file-size deltas per file kind, commit latency; and the allocation census by object type
of the update generations (count and bytes per commit), plus a size histogram.
"""
import random
import sys
from collections import Counter, defaultdict

from explib import *  # noqa: F401,F403


def main():
    k = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    nprops = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    commits = int(sys.argv[3]) if len(sys.argv) > 3 else 200
    target = sys.argv[4] if len(sys.argv) > 4 else "random"
    ptype = sys.argv[5] if len(sys.argv) > 5 else "number"
    load = sys.argv[6] if len(sys.argv) > 6 else "one"
    label = f"c_k{k}_p{nprops}_{target}_{ptype}_{load}"
    rng = random.Random(1234)
    path, cat, db = fresh(label)
    h = db.get_handle("main")
    define_schema(h, nprops=nprops, ptype=ptype)

    def val(i):
        return i if ptype == "number" else f"v{i:06d}"

    values = {f"p{i}": val(i) for i in range(nprops)}
    m0 = list(mark_linear(path).values())[0]
    j0 = journal_size(path)
    t = now()
    ids = []
    if load == "one":
        with h.transaction():
            for _ in range(k):
                ids.append(h.create_record("Item", values))
    else:
        for start in range(0, k, 250):
            with h.transaction():
                for _ in range(min(250, k - start)):
                    ids.append(h.create_record("Item", values))
    load_s = now() - t
    m1 = list(mark_linear(path).values())[0]
    j1 = journal_size(path)
    load_info = {"seconds": load_s, "segment_bytes": m1["used_linear"] - m0["used_linear"],
                 "journal_bytes": j1 - j0, "generation_after_load": m1["generation"]}
    print(f"[{label}] loaded {k} in {load_s:.2f}s seg+={load_info['segment_bytes']} "
          f"jrnl+={load_info['journal_bytes']} gen={m1['generation']}")
    first_update_gen = m1["generation"] + 1
    rows = []
    files_prev = file_sizes(path)
    jprev = journal_size(path)
    mprev = m1["used_linear"]
    for c in range(commits):
        iid = ids[0] if target == "same" else rng.choice(ids)
        prop = "p0" if target in ("same", "random") else f"p{rng.randrange(nprops)}"
        newval = val(100000 + c)
        ts = now()
        h.start_transaction()
        tb = now()
        h.set(iid, prop, newval)
        tc = now()
        h.commit()
        te = now()
        jcur = journal_size(path)
        mcur = list(mark_linear(path).values())[0]["used_linear"]
        fcur = file_sizes(path)
        fdelta = {}
        for f in set(fcur) | set(files_prev):
            d = fcur.get(f, 0) - files_prev.get(f, 0)
            if d:
                fdelta[kind_of(f)] = fdelta.get(kind_of(f), 0) + d
        rows.append({"commit": c, "journal": jcur - jprev, "segment": mcur - mprev,
                     "file_delta_by_kind": fdelta, "set_ms": (tc - tb) * 1e3, "begin_ms": (tb - ts) * 1e3,
                     "commit_ms": (te - tc) * 1e3})
        files_prev, jprev, mprev = fcur, jcur, mcur
    last = list(mark_linear(path).values())[0]
    db.close()
    files_closed = file_sizes(path)
    # census of update generations
    (u, chain), = unit_state(path)
    by_gen_type = defaultdict(Counter)
    by_gen_bytes = defaultdict(Counter)
    hist = Counter()
    for seg in sorted(u.segments):
        for a in u.allocations(seg, end=chain[0]["mark_offset"] if seg == chain[0]["mark_segment"] else None):
            if a.get("anomaly") or a["generation"] < first_update_gen:
                continue
            g = a["generation"]
            by_gen_type[g][a["type"]] += 1
            by_gen_bytes[g][a["type"]] += a["size"] + 64 + a["padding"]
            hist[(a["type"], a["size"])] += 1
    ngen = len(by_gen_type)
    type_totals = Counter()
    type_bytes = Counter()
    for g in by_gen_type:
        type_totals.update(by_gen_type[g])
        type_bytes.update(by_gen_bytes[g])
    per_commit_types = {t: {"allocs_per_commit": type_totals[t] / max(ngen, 1),
                            "bytes_per_commit": type_bytes[t] / max(ngen, 1)} for t in type_totals}
    seg = [r["segment"] for r in rows]
    jr = [r["journal"] for r in rows]
    cm = [r["commit_ms"] for r in rows]
    st = [r["set_ms"] for r in rows]
    filegrowth = sum(files_closed.values()) - sum(files_prev.values())
    res = {
        "label": label, "k": k, "nprops": nprops, "commits": commits, "target": target,
        "ptype": ptype, "load": load_info,
        "segment_per_commit": summarize(seg), "journal_per_commit": summarize(jr),
        "commit_ms": summarize(cm), "set_ms": summarize(st),
        "begin_ms": summarize([r["begin_ms"] for r in rows]),
        "segment_curve_first10": seg[:10], "segment_curve_last10": seg[-10:],
        "allocations_per_commit_by_type": per_commit_types,
        "allocs_per_commit_total": sum(type_totals.values()) / max(ngen, 1),
        "headers_per_commit_bytes": 64 * sum(type_totals.values()) / max(ngen, 1),
        "top_sizes": [(t, s, n) for (t, s), n in hist.most_common(25)],
        "final_mark": last, "files_closed": files_closed,
        "file_growth_on_close": filegrowth, "rows": rows,
    }
    print(f"[{label}] segment/commit {res['segment_per_commit']}")
    print(f"[{label}] journal/commit {res['journal_per_commit']}")
    print(f"[{label}] median ms: begin {res['begin_ms']['median']:.3f} set {res['set_ms']['median']:.3f} "
          f"commit {res['commit_ms']['median']:.2f}")
    print(f"[{label}] allocs/commit {res['allocs_per_commit_total']:.1f}; by type: " + ", ".join(
        f"{t}: {v['allocs_per_commit']:.1f}x {v['bytes_per_commit']:.0f}B" for t, v in
        sorted(per_commit_types.items(), key=lambda kv: -kv[1]['bytes_per_commit'])))
    print(f"[{label}] top sizes: {res['top_sizes'][:12]}")
    print(f"[{label}] files on close: {files_closed}")
    print("saved", save(label, res))


if __name__ == "__main__":
    main()

