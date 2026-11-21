"""Run the operations-log micro-benchmark inside the venv python process."""
import ctypes
import json
import os
import sys
import time

here = os.path.dirname(os.path.abspath(__file__))
lib = ctypes.CDLL(os.path.join(here, "oplog_dll.dll"))
lib.oplog_run.restype = ctypes.c_double
lib.oplog_run.argtypes = [ctypes.c_int, ctypes.c_ulonglong]
lib.oplog_sizeof.restype = ctypes.c_ulonglong
ms = [int(x) for x in sys.argv[1].split(",")] if len(sys.argv) > 1 else [3500, 14008, 28008]
reps = int(sys.argv[2]) if len(sys.argv) > 2 else 3
out = {"sizeof": lib.oplog_sizeof(), "rows": []}
for m in ms:
    ex = [lib.oplog_run(0, m) for _ in range(reps)]
    geo = [lib.oplog_run(1, m) for _ in range(reps)]
    row = {"m": m, "exact_s": ex, "geometric_s": geo, "exact_min": min(ex), "geo_min": min(geo),
           "moves": m * (m - 1) / 2}
    row["ns_per_move"] = (row["exact_min"] - row["geo_min"]) / row["moves"] * 1e9
    out["rows"].append(row)
    print(json.dumps(row), flush=True)
with open(os.path.join(here, "inproc_%s.json" % "_".join(map(str, ms))), "w") as f:
    json.dump(out, f, indent=1)
