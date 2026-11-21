"""System-wide commit charge of N concurrent reader processes of one database (Windows).

Parent: samples GetPerformanceInfo().CommitTotal with N children that only import
gyldan_shared (control), then with N children that also open the database read-only.
Each child reports its own PrivateUsage and then waits for stdin to close.
Usage: mp_commit.py N DB_DIR DBNAME
"""
import ctypes
import json
import os
import subprocess
import sys
import time
from ctypes import wintypes


class PERF(ctypes.Structure):
    _fields_ = [("cb", wintypes.DWORD), ("CommitTotal", ctypes.c_size_t), ("CommitLimit", ctypes.c_size_t),
                ("CommitPeak", ctypes.c_size_t), ("PhysicalTotal", ctypes.c_size_t),
                ("PhysicalAvailable", ctypes.c_size_t), ("SystemCache", ctypes.c_size_t),
                ("KernelTotal", ctypes.c_size_t), ("KernelPaged", ctypes.c_size_t),
                ("KernelNonpaged", ctypes.c_size_t), ("PageSize", ctypes.c_size_t),
                ("HandleCount", wintypes.DWORD), ("ProcessCount", wintypes.DWORD),
                ("ThreadCount", wintypes.DWORD)]


def commit_total():
    p = PERF()
    p.cb = ctypes.sizeof(PERF)
    ctypes.WinDLL("kernel32").K32GetPerformanceInfo(ctypes.byref(p), p.cb)
    return p.CommitTotal * p.PageSize, p.CommitLimit * p.PageSize


CHILD = r'''
import os, sys, ctypes, time
from ctypes import wintypes
os.environ["GYLDAN_ENABLE_LOGS"] = "off"
class PMC(ctypes.Structure):
    _fields_ = [("cb", wintypes.DWORD), ("PageFaultCount", wintypes.DWORD),
                ("PeakWorkingSetSize", ctypes.c_size_t), ("WorkingSetSize", ctypes.c_size_t),
                ("a", ctypes.c_size_t), ("b", ctypes.c_size_t), ("c", ctypes.c_size_t), ("d", ctypes.c_size_t),
                ("PagefileUsage", ctypes.c_size_t), ("PeakPagefileUsage", ctypes.c_size_t),
                ("PrivateUsage", ctypes.c_size_t)]
k = ctypes.WinDLL("kernel32"); k.GetCurrentProcess.restype = wintypes.HANDLE; k.K32GetProcessMemoryInfo.argtypes = [wintypes.HANDLE, ctypes.c_void_p, wintypes.DWORD]
def priv():
    p = PMC(); p.cb = ctypes.sizeof(PMC)
    k.K32GetProcessMemoryInfo(k.GetCurrentProcess(), ctypes.byref(p), p.cb)
    return p.PrivateUsage, p.WorkingSetSize
from gyldan_shared import Catalog
db = None
if sys.argv[1] == "open":
    db = Catalog(sys.argv[2]).open(name=sys.argv[3], read_only=True, log_level="off")
print("READY", *priv(), flush=True)
sys.stdin.read()
'''


def run(mode, n, folder, name):
    py = sys.executable
    base, limit = commit_total()
    kids = [subprocess.Popen([py, "-c", CHILD, mode, folder, name], stdin=subprocess.PIPE,
                             stdout=subprocess.PIPE, text=True) for _ in range(n)]
    privs = []
    for k in kids:
        line = k.stdout.readline().split()
        privs.append((int(line[1]), int(line[2])))
    time.sleep(1.0)
    samples = [commit_total()[0] for _ in range(5)]
    for k in kids:
        k.stdin.close()
        k.wait()
    time.sleep(1.0)
    after = commit_total()[0]
    return {"mode": mode, "n": n, "commit_before_MiB": base / 2**20, "commit_with_children_MiB": min(samples) / 2**20,
            "commit_after_exit_MiB": after / 2**20, "commit_limit_MiB": limit / 2**20,
            "delta_MiB": (min(samples) - base) / 2**20,
            "child_private_MiB": [p / 2**20 for p, w in privs], "child_ws_MiB": [w / 2**20 for p, w in privs]}


def main():
    n, folder, name = int(sys.argv[1]), sys.argv[2], sys.argv[3]
    out = []
    for mode in ("import", "open", "import", "open"):
        r = run(mode, n, folder, name)
        out.append(r)
        print(json.dumps(r), flush=True)
    imp = [r["delta_MiB"] for r in out if r["mode"] == "import"]
    opn = [r["delta_MiB"] for r in out if r["mode"] == "open"]
    summary = {"n": n, "import_delta_MiB": imp, "open_delta_MiB": opn,
               "per_process_open_minus_import_MiB": (sum(opn) / len(opn) - sum(imp) / len(imp)) / n}
    print("SUMMARY", json.dumps(summary))
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f"mp_commit_n{n}.json"), "w") as f:
        json.dump({"runs": out, "summary": summary}, f, indent=1)


if __name__ == "__main__":
    main()
