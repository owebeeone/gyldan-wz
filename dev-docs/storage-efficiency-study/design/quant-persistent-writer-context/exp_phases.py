"""Per-phase OS counters for Shared write transactions (logging off).

Usage: exp_phases.py SRC_DB_DIR LABEL [NTXN]
Copies SRC_DB_DIR (folder containing .gyldan/) to dbs/LABEL (the source is never opened),
opens it read-write, warms up, then for NTXN one-property update transactions measures for
begin (start_transaction), set and commit:
  wall_ms          perf_counter
  thread_cpu_ms    QueryThreadCycleTime of the calling thread / measured TSC rate
  proc_cpu_ms      QueryProcessCycleTime (all threads, incl. the seal worker)
  faults           GetProcessMemoryInfo.PageFaultCount delta (process-wide; soft+hard)
  reads/writes/other  GetProcessIoCounters operation-count deltas (+ read bytes)
Then NTXN 'begin+rollback' transactions (no writes) and NTXN reader-path record() reads.
Writes results/phases_LABEL.json.
"""
import ctypes
import ctypes.wintypes as wt
import json
import os
import shutil
import statistics
import sys
import time

os.environ["GYLDAN_ENABLE_LOGS"] = "off"
HERE = os.path.dirname(os.path.abspath(__file__))
from gyldan_shared import Catalog  # noqa: E402

k32 = ctypes.WinDLL("kernel32", use_last_error=True)
psapi = ctypes.WinDLL("psapi", use_last_error=True)


class PMC(ctypes.Structure):
    _fields_ = [("cb", wt.DWORD), ("PageFaultCount", wt.DWORD), ("PeakWorkingSetSize", ctypes.c_size_t),
                ("WorkingSetSize", ctypes.c_size_t), ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
                ("QuotaPagedPoolUsage", ctypes.c_size_t), ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
                ("QuotaNonPagedPoolUsage", ctypes.c_size_t), ("PagefileUsage", ctypes.c_size_t),
                ("PeakPagefileUsage", ctypes.c_size_t), ("PrivateUsage", ctypes.c_size_t)]


class IOC(ctypes.Structure):
    _fields_ = [(n, ctypes.c_ulonglong) for n in ("ReadOperationCount", "WriteOperationCount",
                                                    "OtherOperationCount", "ReadTransferCount",
                                                    "WriteTransferCount", "OtherTransferCount")]


k32.GetCurrentProcess.restype = wt.HANDLE
k32.GetCurrentThread.restype = wt.HANDLE
psapi.GetProcessMemoryInfo.argtypes = [wt.HANDLE, ctypes.c_void_p, wt.DWORD]
k32.GetProcessIoCounters.argtypes = [wt.HANDLE, ctypes.c_void_p]
k32.QueryThreadCycleTime.argtypes = [wt.HANDLE, ctypes.c_void_p]
k32.QueryProcessCycleTime.argtypes = [wt.HANDLE, ctypes.c_void_p]
PROC = k32.GetCurrentProcess()
THREAD = k32.GetCurrentThread()


def snap():
    pmc = PMC()
    pmc.cb = ctypes.sizeof(PMC)
    psapi.GetProcessMemoryInfo(PROC, ctypes.byref(pmc), pmc.cb)
    ioc = IOC()
    k32.GetProcessIoCounters(PROC, ctypes.byref(ioc))
    tc = ctypes.c_ulonglong()
    k32.QueryThreadCycleTime(THREAD, ctypes.byref(tc))
    pc = ctypes.c_ulonglong()
    k32.QueryProcessCycleTime(PROC, ctypes.byref(pc))
    return (time.perf_counter_ns(), tc.value, pc.value, pmc.PageFaultCount, ioc.ReadOperationCount,
            ioc.WriteOperationCount, ioc.OtherOperationCount, ioc.ReadTransferCount, pmc.PrivateUsage)


def cycles_per_ms():
    a = snap()
    t_end = time.perf_counter() + 0.3
    x = 0
    while time.perf_counter() < t_end:
        x += 1
    b = snap()
    return (b[1] - a[1]) / ((b[0] - a[0]) / 1e6)


CPMS = None


def delta(a, b):
    return {"wall_ms": (b[0] - a[0]) / 1e6, "thread_cpu_ms": (b[1] - a[1]) / CPMS,
            "proc_cpu_ms": (b[2] - a[2]) / CPMS, "faults": b[3] - a[3], "reads": b[4] - a[4],
            "writes": b[5] - a[5], "other_io": b[6] - a[6], "read_bytes": b[7] - a[7],
            "private_mb_after": b[8] / 2**20}


def med(rows, key):
    return statistics.median(r[key] for r in rows)


def summarize(rows):
    keys = rows[0].keys()
    return {k: med(rows, k) for k in keys}


def _force(func, path, exc):
    os.chmod(path, 0o666)
    func(path)


def main():
    global CPMS
    src, label = sys.argv[1], sys.argv[2]
    ntxn = int(sys.argv[3]) if len(sys.argv) > 3 else 30
    dst = os.path.join(HERE, "dbs", label)
    if os.path.exists(dst):
        shutil.rmtree(dst, onexc=_force)
    shutil.copytree(src, dst)
    for root, _, files in os.walk(dst):
        for f in files:
            os.chmod(os.path.join(root, f), 0o666)
    CPMS = cycles_per_ms()
    nseg = sum(1 for n in os.listdir(os.path.join(dst, ".gyldan")) if ".s0" in n)
    seg_size = max(os.path.getsize(os.path.join(dst, ".gyldan", n))
                   for n in os.listdir(os.path.join(dst, ".gyldan")) if ".s0" in n)
    a = snap()
    db = Catalog(dst).open(name="db", read_only=False, log_level="off")
    h = db.get_handle("main")
    b = snap()
    open_cost = delta(a, b)
    cid = h.concept_id("Item")
    iid = list(h.instances_of(cid))[0].get_instance_id()
    # warm-up
    for i in range(5):
        h.start_transaction()
        h.set(iid, "p0", 7_000_000 + i)
        h.commit()
    upd = []
    for i in range(ntxn):
        s0 = snap()
        h.start_transaction()
        s1 = snap()
        h.set(iid, "p0", 8_000_000 + i)
        s2 = snap()
        h.commit()
        s3 = snap()
        upd.append({"begin": delta(s0, s1), "set": delta(s1, s2), "commit": delta(s2, s3)})
        time.sleep(0.02)  # let the seal worker drop the previous writer context
    rb = []
    for i in range(ntxn):
        s0 = snap()
        h.start_transaction()
        s1 = snap()
        h.rollback()
        s2 = snap()
        rb.append({"begin": delta(s0, s1), "rollback": delta(s1, s2)})
        time.sleep(0.02)
    rd = []
    for i in range(ntxn):
        s0 = snap()
        h.record(iid)
        s1 = snap()
        rd.append(delta(s0, s1))
    db.close()
    out = {"label": label, "src": src, "segments": nseg, "segment_size": seg_size, "cycles_per_ms": CPMS,
           "open": open_cost,
           "update": {ph: summarize([r[ph] for r in upd]) for ph in ("begin", "set", "commit")},
           "begin_rollback": {ph: summarize([r[ph] for r in rb]) for ph in ("begin", "rollback")},
           "reader_record": summarize(rd),
           "raw_update": upd}
    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    with open(os.path.join(HERE, "results", f"phases_{label}.json"), "w") as f:
        json.dump(out, f, indent=1)
    print(f"== {label} segments={nseg} size={seg_size} open wall={open_cost['wall_ms']:.1f}ms faults={open_cost['faults']}")
    for name, blk in (("update", out["update"]), ("begin_rollback", out["begin_rollback"])):
        for ph, s in blk.items():
            print(f"  {name:14s} {ph:8s} wall={s['wall_ms']:7.2f} thr_cpu={s['thread_cpu_ms']:7.2f} "
                  f"proc_cpu={s['proc_cpu_ms']:7.2f} faults={s['faults']:7.0f} rd={s['reads']:5.0f} "
                  f"wr={s['writes']:4.0f} oth={s['other_io']:5.0f} rdB={s['read_bytes']:8.0f}")
    s = out["reader_record"]
    print(f"  reader_record           wall={s['wall_ms']:7.2f} thr_cpu={s['thread_cpu_ms']:7.2f} faults={s['faults']:5.0f}")
    shutil.rmtree(dst, onexc=_force)


if __name__ == "__main__":
    main()
