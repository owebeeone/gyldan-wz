"""Attribute the first-open private commit of the native GyldanDB runtime on Windows.

Walks this process's address space (VirtualQuery) before/after opening real databases,
finds the 512 MiB MEM_PRIVATE+MEM_COMMIT registry table (address_table.h:41-48 via
native_operations.cpp:712-723), counts which of its 4 KiB pages are resident
(QueryWorkingSetEx), lists the mapped .gyldan views (GetMappedFileNameW) and computes
what a lazily committed table (two-level 64 KiB leaves, or page-commit + bitmap) would
have committed for exactly the same registrations.

Usage: mem_attrib.py OUT.json SPEC [SPEC ...]   (SPEC = DB_DIR|CONCEPT|DBNAME[|rw])
Only opens copies under this design directory.
"""
import ctypes
import json
import os
import random
import sys
import time
from ctypes import wintypes

os.environ.setdefault("GYLDAN_ENABLE_LOGS", "off")

k32 = ctypes.WinDLL("kernel32", use_last_error=True)
k32.GetCurrentProcess.restype = wintypes.HANDLE
PROC = k32.GetCurrentProcess()


class MBI(ctypes.Structure):
    _fields_ = [("BaseAddress", ctypes.c_uint64), ("AllocationBase", ctypes.c_uint64),
                ("AllocationProtect", wintypes.DWORD), ("PartitionId", wintypes.WORD),
                ("RegionSize", ctypes.c_size_t), ("State", wintypes.DWORD),
                ("Protect", wintypes.DWORD), ("Type", wintypes.DWORD)]


class PMC(ctypes.Structure):
    _fields_ = [("cb", wintypes.DWORD), ("PageFaultCount", wintypes.DWORD),
                ("PeakWorkingSetSize", ctypes.c_size_t), ("WorkingSetSize", ctypes.c_size_t),
                ("QuotaPeakPagedPoolUsage", ctypes.c_size_t), ("QuotaPagedPoolUsage", ctypes.c_size_t),
                ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t), ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
                ("PagefileUsage", ctypes.c_size_t), ("PeakPagefileUsage", ctypes.c_size_t),
                ("PrivateUsage", ctypes.c_size_t)]


class WSEX(ctypes.Structure):
    _fields_ = [("VirtualAddress", ctypes.c_uint64), ("VirtualAttributes", ctypes.c_uint64)]


k32.VirtualQuery.argtypes = [ctypes.c_uint64, ctypes.POINTER(MBI), ctypes.c_size_t]
k32.VirtualQuery.restype = ctypes.c_size_t
k32.K32GetProcessMemoryInfo.argtypes = [wintypes.HANDLE, ctypes.POINTER(PMC), wintypes.DWORD]
k32.K32GetMappedFileNameW.argtypes = [wintypes.HANDLE, ctypes.c_uint64, wintypes.LPWSTR, wintypes.DWORD]
k32.K32QueryWorkingSetEx.argtypes = [wintypes.HANDLE, ctypes.c_void_p, wintypes.DWORD]

MEM_COMMIT, MEM_RESERVE = 0x1000, 0x2000
MEM_PRIVATE, MEM_MAPPED, MEM_IMAGE = 0x20000, 0x40000, 0x1000000
MiB = 2**20
REGISTRY_BYTES = (2**48 // 2**22) * 8  # 512 MiB


def mem():
    p = PMC()
    p.cb = ctypes.sizeof(PMC)
    k32.K32GetProcessMemoryInfo(PROC, ctypes.byref(p), p.cb)
    return {"private_MiB": p.PrivateUsage / MiB, "ws_MiB": p.WorkingSetSize / MiB}


def regions():
    out = []
    addr = 0
    m = MBI()
    while addr < 2**47:
        if not k32.VirtualQuery(addr, ctypes.byref(m), ctypes.sizeof(m)):
            break
        out.append((m.BaseAddress, m.RegionSize, m.State, m.Type, m.AllocationBase))
        addr = m.BaseAddress + m.RegionSize
    return out


def private_committed(regs):
    return {(b, s) for b, s, st, ty, ab in regs if st == MEM_COMMIT and ty == MEM_PRIVATE}


def mapped_name(addr):
    buf = ctypes.create_unicode_buffer(1024)
    n = k32.K32GetMappedFileNameW(PROC, addr, buf, 1024)
    return buf.value if n else ""


def gyldan_views(regs):
    views = []
    for b, s, st, ty, ab in regs:
        if ty == MEM_MAPPED and st == MEM_COMMIT:
            name = mapped_name(b)
            if name.endswith(".gyldan"):
                views.append({"base": b, "size": s, "name": name.rsplit("\\", 1)[-1]})
            elif not name and b % (1 << 22) == 0:
                views.append({"base": b, "size": s, "name": "(unnamed 4MiB-aligned view)"})
    return views


def resident_pages(base, size):
    n = size // 4096
    arr = (WSEX * n)()
    for i in range(n):
        arr[i].VirtualAddress = base + i * 4096
    if not k32.K32QueryWorkingSetEx(PROC, arr, ctypes.sizeof(arr)):
        raise OSError(ctypes.get_last_error())
    return [i for i in range(n) if arr[i].VirtualAttributes & 1]


class AddrReg(ctypes.Structure):
    # address_table.h:9-16 (x64 MSVC layout)
    _fields_ = [("context", ctypes.c_uint64), ("binding", ctypes.c_uint64),
                ("number", ctypes.c_uint16), ("base", ctypes.c_uint64),
                ("capacity", ctypes.c_uint64), ("end", ctypes.c_uint64)]


def registry_entries(rb, pages):
    """Read the non-zero registry entries in resident pages (never touches other pages)."""
    out = []
    for pg in pages:
        arr = (ctypes.c_uint64 * 512).from_address(rb + pg * 4096)
        for j in range(512):
            v = arr[j]
            if v:
                rec = AddrReg.from_address(v)
                out.append({"slice": pg * 512 + j, "va": hex((pg * 512 + j) << 22), "record": hex(v),
                            "number": rec.number, "base": hex(rec.base), "capacity": rec.capacity})
    return out


def find_registry(regs):
    hits = [(b, s) for b, s, st, ty, ab in regs
            if st == MEM_COMMIT and ty == MEM_PRIVATE and s == REGISTRY_BYTES and b == ab]
    return hits


def lazy_cost(slices):
    """Commit a lazy table would need for the given set of registered 4 MiB slice indices."""
    leaves = {s >> 13 for s in slices}        # 8192 entries x 8 B = 64 KiB leaf, 32 GiB VA
    pages = {s >> 9 for s in slices}          # 512 entries x 8 B = 4 KiB page, 2 GiB VA
    return {"distinct_slices": len(slices),
            "two_level_leaves": len(leaves),
            "two_level_commit_KiB": 64 + 64 * len(leaves),
            "page_commit_pages": len(pages),
            "page_commit_KiB": 16 + 4 * len(pages)}


def slices_of(views):
    out = set()
    for v in views:
        first = v["base"] >> 22
        count = (v["size"] + 2**22 - 1) >> 22
        out.update(range(first, first + count))
    return out


def main():
    out_path = sys.argv[1]
    specs = sys.argv[2:]
    report = {"steps": []}
    t = time.perf_counter()
    from gyldan_shared import Catalog  # noqa: E402
    report["import_s"] = time.perf_counter() - t
    r0 = regions()
    m0 = mem()
    pc0 = private_committed(r0)
    report["baseline"] = m0
    report["registry_before_open"] = len(find_registry(r0))
    ever_slices = set()
    for spec in specs:
        parts = spec.split("|")
        folder, concept, dbname = parts[0], parts[1], parts[2]
        rw = len(parts) > 3 and parts[3] == "rw"
        cat = Catalog(folder)
        t = time.perf_counter()
        db = cat.open(name=dbname, read_only=not rw, log_level="off")
        open_s = time.perf_counter() - t
        h = db.get_handle("main")
        reads_s = None
        ids = []
        if concept:
            cid = h.concept_id(concept)
            ids = h._call("instances", cid)
            rng = random.Random(1)
            t = time.perf_counter()
            for i in [rng.choice(ids) for _ in range(500)]:
                h._core("try_get", i, "p0", None)
            reads_s = time.perf_counter() - t
        if rw and ids:
            h.start_transaction()
            h.set(ids[0], "p0", 4242)
            h.commit()
        r1 = regions()
        m1 = mem()
        views = gyldan_views(r1)
        sl = slices_of(views)
        ever_slices |= sl
        reg = find_registry(r1)
        step = {"db": os.path.basename(folder), "rw": rw, "open_s": open_s, "reads_500_s": reads_s,
                "mem_open": m1, "registry_regions": [hex(b) for b, s in reg],
                "views": [{"base": hex(v["base"]), "size": v["size"], "file": v["name"][-40:]} for v in views],
                "lazy_cost_this_db": lazy_cost(sl)}
        if reg:
            rb = reg[0][0]
            res = resident_pages(rb, REGISTRY_BYTES)
            step["registry_resident_pages"] = len(res)
            step["registry_resident_page_idx"] = res[:64]
            ents = registry_entries(rb, res)
            step["registry_entries"] = ents
            sl = {e["slice"] for e in ents}
            ever_slices |= sl
            step["lazy_cost_this_db"] = lazy_cost(sl)
            step["records"] = sorted({(e["record"], e["number"], e["base"], e["capacity"]) for e in ents},
                                     key=lambda x: x[1])
            # pages a lazy table would hold for the registrations seen so far
            step["expected_pages_from_ever_slices"] = sorted({s >> 9 for s in ever_slices})[:64]
        new_priv = sorted(private_committed(r1) - pc0, key=lambda x: -x[1])
        step["new_private_committed_regions_top"] = [(hex(b), s) for b, s in new_priv[:12]]
        step["new_private_committed_total_MiB"] = sum(s for b, s in new_priv) / MiB
        db.close()
        m2 = mem()
        step["mem_closed"] = m2
        r2 = regions()
        step["registry_after_close"] = len(find_registry(r2))
        report["steps"].append(step)
        print(json.dumps({k: v for k, v in step.items() if k not in ("views", "registry_entries")}, default=str)[:1500], flush=True)
    report["ever"] = lazy_cost(ever_slices)
    report["ever_slice_windows_32GiB"] = sorted({hex((s >> 13) << 35) for s in ever_slices})
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=1, default=str)
    print("EVER", json.dumps(report["ever"]))


if __name__ == "__main__":
    main()
