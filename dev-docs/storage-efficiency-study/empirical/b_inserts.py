"""(b) Growth from inserting N instances: one transaction vs N small transactions.

Schema: concept Item with nprops number properties (default 1). Each new instance sets all props.
Records journal bytes, segment allocator bytes (decoded from generation chain), file sizes,
and an allocation census by object type for the insert generations.
"""
import sys

from explib import *  # noqa: F401,F403


def run(n, mode, nprops=1, label=None):
    label = label or f"b_{mode}_{n}_p{nprops}"
    path, cat, db = fresh(label)
    h = db.get_handle("main")
    define_schema(h, nprops=nprops)
    base_mark = list(mark_linear(path).values())[0]
    base_gen = base_mark["generation"]
    base_j = journal_size(path)
    base_files = sizes_by_kind(path)
    values = {f"p{i}": i for i in range(nprops)}
    t0 = now()
    ids = []
    if mode == "one_txn":
        with h.transaction():
            for _ in range(n):
                ids.append(h.create_record("Item", values))
    else:
        for _ in range(n):
            with h.transaction():
                ids.append(h.create_record("Item", values))
    elapsed = now() - t0
    m = list(mark_linear(path).values())[0]
    j = journal_size(path)
    files_open = sizes_by_kind(path)
    db.close()
    files_closed = sizes_by_kind(path)
    census = gen_census(path, base_gen + 1)
    seg_bytes = m["used_linear"] - base_mark["used_linear"]
    res = {
        "label": label, "n": n, "mode": mode, "nprops": nprops,
        "commits": m["generation"] - base_gen,
        "segment_bytes": seg_bytes, "segment_bytes_per_instance": seg_bytes / n,
        "journal_bytes": j - base_j, "journal_bytes_per_instance": (j - base_j) / n,
        "files_before": base_files, "files_open": files_open, "files_closed": files_closed,
        "file_growth_total": sum(files_closed.values()) - sum(base_files.values()),
        "seconds": elapsed, "us_per_instance": elapsed / n * 1e6,
        "census_by_type": {t: {"count": v[0], "payload": v[1], "headers": v[2], "padding": v[3]}
                           for t, v in census["by_type"].items()},
    }
    return res


def main():
    sizes = [int(x) for x in sys.argv[1:]] or [1, 10, 100, 1000]
    out = []
    for n in sizes:
        for mode in ("one_txn", "per_txn"):
            r = run(n, mode)
            out.append(r)
            print(f"N={n:6d} {mode:8s} commits={r['commits']:5d} seg={r['segment_bytes']:10d} "
                  f"({r['segment_bytes_per_instance']:9.1f}/inst) jrnl={r['journal_bytes']:9d} "
                  f"({r['journal_bytes_per_instance']:7.1f}/inst) files+={r['file_growth_total']:10d} "
                  f"{r['us_per_instance']:8.1f}us/inst")
            ct = r["census_by_type"]
            tot = sum(v["payload"] + v["headers"] + v["padding"] for v in ct.values())
            parts = ", ".join(f"{t}:{v['count']}x/{v['payload'] + v['headers'] + v['padding']}B"
                              for t, v in sorted(ct.items(), key=lambda kv: -(kv[1]['payload'] + kv[1]['headers'])))
            hdr = sum(v["headers"] for v in ct.values())
            print(f"      census total={tot} headers={hdr} ({hdr / max(tot, 1):.1%}) :: {parts}")
    print("saved", save("b_inserts_" + "_".join(map(str, sizes)), out))


if __name__ == "__main__":
    main()
