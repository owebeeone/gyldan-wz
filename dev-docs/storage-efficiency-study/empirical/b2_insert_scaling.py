"""Per-chunk insert latency inside one large transaction, and across batched transactions.

Usage: b2_insert_scaling.py TOTAL CHUNK MODE   (MODE = one_txn | batch_txn)
Prints time per instance for each chunk, the commit time, and the segment/journal bytes per chunk.
"""
import sys

from explib import *  # noqa: F401,F403


def main():
    total = int(sys.argv[1]) if len(sys.argv) > 1 else 3000
    chunk = int(sys.argv[2]) if len(sys.argv) > 2 else 250
    mode = sys.argv[3] if len(sys.argv) > 3 else "one_txn"
    label = f"b2_{mode}_{total}_{chunk}"
    path, cat, db = fresh(label)
    h = db.get_handle("main")
    define_schema(h, nprops=1)
    rows = []
    m0 = list(mark_linear(path).values())[0]["used_linear"]
    j0 = journal_size(path)
    if mode == "one_txn":
        h.start_transaction()
    done = 0
    while done < total:
        if mode == "batch_txn":
            h.start_transaction()
        t = now()
        for _ in range(chunk):
            h.create_record("Item", {"p0": done})
            done += 1
        tc = now()
        commit_s = 0.0
        if mode == "batch_txn":
            h.commit()
            commit_s = now() - tc
        m = list(mark_linear(path).values())[0]["used_linear"]
        j = journal_size(path)
        rows.append({"done": done, "us_per_create": (tc - t) / chunk * 1e6, "commit_s": commit_s,
                     "segment": m - m0, "journal": j - j0})
        print(f"{done:7d} create {rows[-1]['us_per_create']:9.1f} us/inst  commit {commit_s * 1e3:8.1f} ms "
              f"seg+={m - m0:10d} ({(m - m0) / chunk:8.1f}/inst) jrnl+={j - j0:8d}", flush=True)
        m0, j0 = m, j
    if mode == "one_txn":
        t = now()
        h.commit()
        c = now() - t
        m = list(mark_linear(path).values())[0]["used_linear"]
        j = journal_size(path)
        print(f"final commit {c:.3f}s seg+={m - m0} ({(m - m0) / total:.1f}/inst) jrnl+={j - j0}")
        rows.append({"final_commit_s": c, "segment": m - m0, "journal": j - j0})
    db.close()
    print("files", sizes_by_kind(path))
    print("saved", save(label, rows))


if __name__ == "__main__":
    main()
