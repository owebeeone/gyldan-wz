"""Does transaction begin/commit latency grow with HISTORY (segments) at constant data size?

Usage: g_history.py COMMITS [K] [segment_size_bytes]
K instances (default 1), then COMMITS single-property updates. Records begin/set/commit latency,
segment bytes per commit and number of segment files, in buckets of 250 commits.
"""
import random
import sys

from explib import *  # noqa: F401,F403


def main():
    commits = int(sys.argv[1]) if len(sys.argv) > 1 else 4000
    k = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    seg_size = int(sys.argv[3]) if len(sys.argv) > 3 else None
    label = f"g_hist_k{k}_c{commits}_s{seg_size or 'default'}"
    path, cat, db = fresh(label, segment_size=seg_size)
    h = db.get_handle("main")
    define_schema(h, nprops=1)
    ids = []
    for start in range(0, k, 250):
        with h.transaction():
            for i in range(start, min(k, start + 250)):
                ids.append(h.create_record("Item", {"p0": i}))
    rng = random.Random(3)
    rows = []
    bucket = []
    m_prev = list(mark_linear(path).values())[0]["used_linear"]
    for c in range(commits):
        t0 = now()
        h.start_transaction()
        t1 = now()
        h.set(rng.choice(ids), "p0", 1_000_000 + c)
        t2 = now()
        h.commit()
        t3 = now()
        bucket.append(((t1 - t0) * 1e3, (t2 - t1) * 1e3, (t3 - t2) * 1e3))
        if len(bucket) == 250 or c == commits - 1:
            m = list(mark_linear(path).values())[0]
            nseg = sum(1 for f in file_sizes(path) if kind_of(f) == "segment")
            b = [x[0] for x in bucket]
            s = [x[1] for x in bucket]
            cm = [x[2] for x in bucket]
            row = {"commits_done": c + 1, "segments": nseg, "used_linear": m["used_linear"],
                   "seg_bytes_per_commit": (m["used_linear"] - m_prev) / len(bucket),
                   "begin_ms_median": statistics.median(b), "set_ms_median": statistics.median(s),
                   "commit_ms_median": statistics.median(cm)}
            rows.append(row)
            print(f"{c + 1:6d} segs={nseg:3d} used={m['used_linear'] / 2**20:8.1f}MiB "
                  f"seg/commit={row['seg_bytes_per_commit']:8.0f} begin={row['begin_ms_median']:7.2f}ms "
                  f"set={row['set_ms_median']:6.3f}ms commit={row['commit_ms_median']:7.2f}ms", flush=True)
            m_prev = m["used_linear"]
            bucket = []
    db.close()
    print("files", sizes_by_kind(path), "journal", journal_size(path))
    print("saved", save(label, rows))


if __name__ == "__main__":
    main()
