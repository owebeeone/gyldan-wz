"""Open (writable and read-only) latency vs database size for existing DBs under dbs/."""
import os
import sys

from explib import *  # noqa: F401,F403

labels = sys.argv[1:]
for label in labels:
    path = os.path.join(DBS, label)
    cat = Catalog(path)
    size = sum(sizes_by_kind(path).values())
    res = []
    for ro in (False, True, False):
        t = now()
        db = cat.open(name="db", read_only=ro, log_level="off")
        h = db.get_handle("main")
        t1 = now()
        h.version
        t2 = now()
        db.close()
        t3 = now()
        res.append(f"{'ro' if ro else 'rw'} open {1e3 * (t1 - t):7.1f}ms first-call {1e3 * (t2 - t1):5.2f}ms close {1e3 * (t3 - t2):6.1f}ms")
    print(f"{label:38s} {size / 2**20:7.1f} MiB :: " + " | ".join(res))
