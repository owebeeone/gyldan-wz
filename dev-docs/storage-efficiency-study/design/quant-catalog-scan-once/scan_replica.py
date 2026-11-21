"""ctypes replica of the Win32 syscall sequence of one Catalog::scan (no C++ work).

Usage: scan_replica.py DBDIR [DBDIR...]
Per scan (gyldan-catalog catalog.h:127-204, gyldan-files platform/windows/native_operations.cpp):
  2 x directory listing (FindFirstFileW/FindNextFileW/FindClose: leftovers() + entries())
  per non-operational entry: CreateFileW(GENERIC_READ, share all, OPEN_EXISTING)
    GetFileInformationByHandleEx(FileStandardInfo), GetFileInformationByHandleEx(FileIdInfo)
    [open_native :253-280]; GetFileInformationByHandleEx(FileIdInfo) [physical :582];
    GetFileInformationByHandle [names :586]; 3 x (SetFilePointerEx + ReadFile) [bounded_read
    catalog.h:66-92, read :511-525]; CloseHandle.
Reports listing time, per-file time, and the total, so the in-process measurement
(scan_cost_native.py / inject_f.py) can be split into syscalls vs C++ work.
"""
import ctypes
import ctypes.wintypes as wt
import json
import os
import statistics
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
k32 = ctypes.WinDLL("kernel32", use_last_error=True)
INVALID = ctypes.c_void_p(-1).value


class WIN32_FIND_DATAW(ctypes.Structure):
    _fields_ = [("dwFileAttributes", wt.DWORD), ("ftCreationTime", wt.FILETIME),
                ("ftLastAccessTime", wt.FILETIME), ("ftLastWriteTime", wt.FILETIME),
                ("nFileSizeHigh", wt.DWORD), ("nFileSizeLow", wt.DWORD),
                ("dwReserved0", wt.DWORD), ("dwReserved1", wt.DWORD),
                ("cFileName", wt.WCHAR * 260), ("cAlternateFileName", wt.WCHAR * 14)]


k32.FindFirstFileW.restype = wt.HANDLE
k32.FindFirstFileW.argtypes = [wt.LPCWSTR, ctypes.POINTER(WIN32_FIND_DATAW)]
k32.FindNextFileW.argtypes = [wt.HANDLE, ctypes.POINTER(WIN32_FIND_DATAW)]
k32.FindClose.argtypes = [wt.HANDLE]
k32.CreateFileW.restype = wt.HANDLE
k32.CreateFileW.argtypes = [wt.LPCWSTR, wt.DWORD, wt.DWORD, ctypes.c_void_p, wt.DWORD, wt.DWORD, wt.HANDLE]
k32.GetFileInformationByHandleEx.argtypes = [wt.HANDLE, ctypes.c_int, ctypes.c_void_p, wt.DWORD]
k32.GetFileInformationByHandle.argtypes = [wt.HANDLE, ctypes.c_void_p]
k32.SetFilePointerEx.argtypes = [wt.HANDLE, ctypes.c_longlong, ctypes.c_void_p, wt.DWORD]
k32.ReadFile.argtypes = [wt.HANDLE, ctypes.c_void_p, wt.DWORD, ctypes.POINTER(wt.DWORD), ctypes.c_void_p]
k32.CloseHandle.argtypes = [wt.HANDLE]
GENERIC_READ = 0x80000000
SHARE_ALL = 7
OPEN_EXISTING = 3
FileStandardInfo, FileIdInfo = 1, 18


def listing(folder):
    data = WIN32_FIND_DATAW()
    h = k32.FindFirstFileW(folder + "\\*", ctypes.byref(data))
    names = []
    if h == INVALID:
        return names
    while True:
        n = data.cFileName
        if n not in (".", ".."):
            names.append(n)
        if not k32.FindNextFileW(h, ctypes.byref(data)):
            break
    k32.FindClose(h)
    return names


buf_std = ctypes.create_string_buffer(64)
buf_id = ctypes.create_string_buffer(64)
buf_info = ctypes.create_string_buffer(64)
buf = ctypes.create_string_buffer(512)
got = wt.DWORD()


def one_file(path):
    h = k32.CreateFileW(path, GENERIC_READ, SHARE_ALL, None, OPEN_EXISTING, 0x80, None)
    if h == INVALID:
        raise OSError(ctypes.get_last_error(), path)
    k32.GetFileInformationByHandleEx(h, FileStandardInfo, buf_std, 24)
    k32.GetFileInformationByHandleEx(h, FileIdInfo, buf_id, 24)
    k32.GetFileInformationByHandleEx(h, FileIdInfo, buf_id, 24)
    k32.GetFileInformationByHandle(h, buf_info)
    for off, n in ((0, 64), (64, 64), (128, 256)):
        k32.SetFilePointerEx(h, off, None, 0)
        k32.ReadFile(h, buf, n, ctypes.byref(got), None)
    k32.CloseHandle(h)


def scan(folder):
    t0 = time.perf_counter()
    listing(folder)
    names = sorted(listing(folder))
    t1 = time.perf_counter()
    for n in names:
        if n.startswith(".gyldan-"):
            continue
        one_file(folder + "\\" + n)
    t2 = time.perf_counter()
    return (t1 - t0) * 1e6, (t2 - t1) * 1e6


def main():
    # Python/ctypes call overhead per syscall-like call (GetCurrentProcessId).
    t0 = time.perf_counter()
    for _ in range(20000):
        k32.GetCurrentProcessId()
    call_us = (time.perf_counter() - t0) / 20000 * 1e6
    out = {"ctypes_call_overhead_us": call_us, "folders": []}
    print(f"ctypes call overhead ~{call_us:.2f}us/call (13 calls/file)")
    for d in sys.argv[1:]:
        folder = "\\\\?\\" + os.path.abspath(os.path.join(d, ".gyldan"))
        F = sum(1 for n in listing(folder) if not n.startswith(".gyldan-"))
        E = len(listing(folder))
        scan(folder)
        L, P = [], []
        for _ in range(200):
            a, b = scan(folder)
            L.append(a)
            P.append(b)
        row = {"db": os.path.basename(d), "F": F, "entries": E,
               "listing_x2_us": statistics.median(L), "files_us": statistics.median(P),
               "per_file_us": statistics.median(P) / F,
               "per_file_us_minus_ctypes": statistics.median(P) / F - 13 * call_us,
               "scan_us": statistics.median(L) + statistics.median(P)}
        out["folders"].append(row)
        print(f"{row['db']:24s} F={F:3d} entries={E:3d} listing x2={row['listing_x2_us']:6.0f}us "
              f"files={row['files_us']:7.0f}us per-file={row['per_file_us']:5.1f}us "
              f"(-ctypes {row['per_file_us_minus_ctypes']:5.1f}) scan={row['scan_us']:7.0f}us", flush=True)
    with open(os.path.join(HERE, "results", "scan_replica.json"), "w") as f:
        json.dump(out, f, indent=1)


if __name__ == "__main__":
    main()
