"""File-size helpers for Windows: logical size, allocation size, compressed/sparse on-disk size."""
import ctypes
import os
from ctypes import wintypes

kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)

GetCompressedFileSizeW = kernel32.GetCompressedFileSizeW
GetCompressedFileSizeW.argtypes = [wintypes.LPCWSTR, ctypes.POINTER(wintypes.DWORD)]
GetCompressedFileSizeW.restype = wintypes.DWORD

CreateFileW = kernel32.CreateFileW
CreateFileW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, wintypes.LPVOID,
                        wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE]
CreateFileW.restype = wintypes.HANDLE
CloseHandle = kernel32.CloseHandle
GetFileInformationByHandleEx = kernel32.GetFileInformationByHandleEx
GetFileInformationByHandleEx.argtypes = [wintypes.HANDLE, ctypes.c_int, wintypes.LPVOID, wintypes.DWORD]
GetFileInformationByHandleEx.restype = wintypes.BOOL
GetFileAttributesW = kernel32.GetFileAttributesW
GetFileAttributesW.argtypes = [wintypes.LPCWSTR]
GetFileAttributesW.restype = wintypes.DWORD

INVALID_HANDLE = wintypes.HANDLE(-1).value
FILE_READ_ATTRIBUTES = 0x80
SHARE_ALL = 0x7
OPEN_EXISTING = 3
FILE_FLAG_BACKUP_SEMANTICS = 0x02000000
FileStandardInfo = 1


class FILE_STANDARD_INFO(ctypes.Structure):
    _fields_ = [("AllocationSize", ctypes.c_longlong), ("EndOfFile", ctypes.c_longlong),
                ("NumberOfLinks", wintypes.DWORD), ("DeletePending", ctypes.c_ubyte),
                ("Directory", ctypes.c_ubyte)]


def compressed_size(path):
    high = wintypes.DWORD(0)
    low = GetCompressedFileSizeW(path, ctypes.byref(high))
    if low == 0xFFFFFFFF and ctypes.get_last_error() != 0:
        return None
    return (high.value << 32) | low


def allocation_size(path):
    h = CreateFileW(path, FILE_READ_ATTRIBUTES, SHARE_ALL, None, OPEN_EXISTING,
                    FILE_FLAG_BACKUP_SEMANTICS, None)
    if h == INVALID_HANDLE or h is None:
        return None
    try:
        info = FILE_STANDARD_INFO()
        if not GetFileInformationByHandleEx(h, FileStandardInfo, ctypes.byref(info), ctypes.sizeof(info)):
            return None
        return info.AllocationSize
    finally:
        CloseHandle(h)


def attrs(path):
    a = GetFileAttributesW(path)
    flags = []
    if a & 0x200:
        flags.append("sparse")
    if a & 0x800:
        flags.append("compressed")
    return ",".join(flags)


def snapshot(root):
    """Return {relpath: (logical, allocation, on_disk, attrs)} for every file under root."""
    out = {}
    for dirpath, _dirs, files in os.walk(root):
        for f in files:
            p = os.path.join(dirpath, f)
            rel = os.path.relpath(p, root)
            try:
                logical = os.path.getsize(p)
            except OSError:
                continue
            out[rel] = (logical, allocation_size(p), compressed_size(p), attrs(p))
    return out


def totals(snap, exclude_logs=True):
    lg = al = od = 0
    for rel, (l, a, o, _f) in snap.items():
        if exclude_logs and (rel.split(os.sep)[-2:-1] == ["logs"] or rel.endswith(".log")):
            continue
        lg += l
        al += a or 0
        od += o or 0
    return lg, al, od


def classify(rel):
    """Group files by kind using name heuristics (refined after first inspection)."""
    name = os.path.basename(rel).lower()
    if "logs" in rel.split(os.sep):
        return "log"
    for token in ("journal", "segment", "root", "lock", "catalog", "ot", "seg"):
        if token in name:
            return token
    ext = os.path.splitext(name)[1]
    return ext or name


def by_kind(snap):
    agg = {}
    for rel, (l, a, o, _f) in snap.items():
        k = classify(rel)
        x = agg.setdefault(k, [0, 0, 0, 0])
        x[0] += 1
        x[1] += l
        x[2] += a or 0
        x[3] += o or 0
    return agg


def diff(before, after):
    rows = []
    for rel in sorted(set(before) | set(after)):
        b = before.get(rel, (0, 0, 0, ""))
        a = after.get(rel, (0, 0, 0, ""))
        if b[:3] != a[:3]:
            rows.append((rel, a[0] - b[0], (a[1] or 0) - (b[1] or 0), (a[2] or 0) - (b[2] or 0),
                         rel not in before, rel not in after))
    return rows


def print_snapshot(snap, title=""):
    if title:
        print(f"== {title}")
    print(f"{'file':70s} {'logical':>12s} {'alloc':>12s} {'ondisk':>12s} attrs")
    for rel in sorted(snap):
        l, a, o, f = snap[rel]
        print(f"{rel:70s} {l:12d} {a if a is not None else -1:12d} {o if o is not None else -1:12d} {f}")
    lg, al, od = totals(snap, exclude_logs=False)
    print(f"{'TOTAL (' + str(len(snap)) + ' files)':70s} {lg:12d} {al:12d} {od:12d}")
