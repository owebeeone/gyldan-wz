"""Compare every at(version) read (all instances, p0) between two DB copies (ref vs rebuilt)."""
import os, sys, time
os.environ.setdefault("GYLDAN_ENABLE_LOGS", "off")
from gyldan_shared import Catalog

def dump(path, step):
    db = Catalog(path).open(name="db", read_only=True, log_level="off")
    h = db.get_handle("main")
    cid = h.concept_id("Item")
    ids = [x.get_instance_id() for x in h.instances_of(cid)]
    versions = list(h.versions())
    out = {}
    for c in versions[::step] + [versions[-1]]:
        v = h.at(c)
        row = []
        for i in ids:
            try:
                row.append(repr(v._core("try_get", i, "p0", None)))
            except Exception as e:
                row.append("ERR " + type(e).__name__)
        out[c] = tuple(row)
    db.close()
    return versions, ids, out

a, b, step = sys.argv[1], sys.argv[2], int(sys.argv[3])
t = time.perf_counter()
va, ia, oa = dump(a, step)
vb, ib, ob = dump(b, step)
diff = [c for c in oa if oa.get(c) != ob.get(c)]
errs = sum(1 for r in oa.values() for x in r if x.startswith("ERR"))
print({"versions_a": len(va), "versions_b": len(vb), "versions_equal": va == vb, "ids_equal": ia == ib,
       "compared_versions": len(oa), "cells": sum(len(r) for r in oa.values()), "error_cells_ref": errs,
       "differing_versions": diff[:10], "sample_ref": {k: oa[k][:3] for k in list(oa)[:2] + list(oa)[-1:]},
       "seconds": round(time.perf_counter() - t, 1)})
