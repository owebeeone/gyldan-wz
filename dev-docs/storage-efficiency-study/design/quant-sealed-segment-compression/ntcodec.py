"""Real Windows codecs (ntdll RtlCompressBuffer) and on-disk allocation models.

Models (NTFS, 4 KiB clusters):
  lznt1_unit:  NTFS native compression (FSCTL_SET_COMPRESSION / compact /c).
               64 KiB compression unit = 16 clusters. A unit that is all zero
               takes 0 clusters (sparse). Otherwise compressed with LZNT1
               (4 KiB internal chunks); stored compressed in ceil(c/4096)
               clusters if that saves at least one cluster, else 16 clusters.
  wof_xpress:  WOF (FSCTL_SET_EXTERNAL_BACKING, compact /c /exe:xpressNk).
               Each N KiB chunk compressed independently with XPRESS-Huffman,
               stored raw if no gain; chunks packed back-to-back after a chunk
               offset table of 4 B per chunk (minus one); whole stream rounded
               up to one cluster. Main stream holds no clusters.
The models are validated against compact.exe on copies (measure_real.py).
"""
import ctypes
import ctypes.wintypes as w
import time

ntdll = ctypes.WinDLL('ntdll')
kernel32 = ctypes.WinDLL('kernel32', use_last_error=True)

FMT_LZNT1 = 2
FMT_XPRESS = 3
FMT_XPRESS_HUFF = 4
ENGINE_STANDARD = 0
ENGINE_MAXIMUM = 0x100
STATUS_BUFFER_ALL_ZEROS = 0x00000117
CLUSTER = 4096

ntdll.RtlGetCompressionWorkSpaceSize.argtypes = [w.USHORT, ctypes.POINTER(w.ULONG), ctypes.POINTER(w.ULONG)]
ntdll.RtlGetCompressionWorkSpaceSize.restype = w.LONG
ntdll.RtlCompressBuffer.argtypes = [w.USHORT, ctypes.c_void_p, w.ULONG, ctypes.c_void_p, w.ULONG, w.ULONG,
                                    ctypes.POINTER(w.ULONG), ctypes.c_void_p]
ntdll.RtlCompressBuffer.restype = w.LONG
ntdll.RtlDecompressBufferEx.argtypes = [w.USHORT, ctypes.c_void_p, w.ULONG, ctypes.c_void_p, w.ULONG,
                                        ctypes.POINTER(w.ULONG), ctypes.c_void_p]
ntdll.RtlDecompressBufferEx.restype = w.LONG

_ws = {}


def _workspace(fmt):
    if fmt not in _ws:
        a = w.ULONG(); b = w.ULONG()
        st = ntdll.RtlGetCompressionWorkSpaceSize(fmt, ctypes.byref(a), ctypes.byref(b))
        if st != 0:
            raise OSError(f"workspace status {st:#x}")
        _ws[fmt] = (ctypes.create_string_buffer(max(a.value, 1)), ctypes.create_string_buffer(max(b.value, 1)))
    return _ws[fmt]


_out = ctypes.create_string_buffer(1 << 21)


def compress(data, fmt, chunk=4096):
    """Return compressed bytes, or None if the buffer is all zeros."""
    ws, _ = _workspace(fmt)
    src = ctypes.create_string_buffer(bytes(data), len(data))
    final = w.ULONG()
    st = ntdll.RtlCompressBuffer(fmt, src, len(data), _out, len(_out), chunk, ctypes.byref(final), ws)
    if st == STATUS_BUFFER_ALL_ZEROS:
        return None
    if st != 0:
        raise OSError(f"compress status {st & 0xffffffff:#x}")
    return _out.raw[:final.value]


def decompress(comp, fmt, size):
    _, frag = _workspace(fmt)
    dst = ctypes.create_string_buffer(size)
    src = ctypes.create_string_buffer(comp, len(comp))
    final = w.ULONG()
    st = ntdll.RtlDecompressBufferEx(fmt, dst, size, src, len(comp), ctypes.byref(final), frag)
    if st != 0:
        raise OSError(f"decompress status {st & 0xffffffff:#x}")
    return dst.raw[:final.value]


def lznt1_unit_clusters(unit):
    """Clusters NTFS allocates for one 64 KiB compression unit."""
    full = (len(unit) + CLUSTER - 1) // CLUSTER
    if unit.count(0) == len(unit):
        return 0
    c = compress(unit, FMT_LZNT1, 4096)
    if c is None:
        return 0
    k = (len(c) + CLUSTER - 1) // CLUSTER
    return k if k < full else full


def lznt1_unit_list(data, unit=65536):
    return [lznt1_unit_clusters(data[i:i + unit]) * CLUSTER for i in range(0, len(data), unit)]


def wof_chunk_list(data, chunk, fmt=FMT_XPRESS_HUFF):
    """Stored bytes per chunk (raw if no gain); excludes table and rounding."""
    out = []
    for i in range(0, len(data), chunk):
        c = data[i:i + chunk]
        z = compress(c, fmt, 4096)
        zl = 0 if z is None else len(z)
        if z is None:
            # all-zero chunk: XPRESS still emits a small block; model as tiny
            zl = len(compress(c + b'\x01', fmt, 4096) or b'') or 8
        out.append(zl if zl < len(c) else len(c))
    return out


def wof_file_bytes(data, chunk, fmt=FMT_XPRESS_HUFF):
    chunks = wof_chunk_list(data, chunk, fmt)
    table = 4 * max(len(chunks) - 1, 0)
    total = table + sum(chunks)
    return ((total + CLUSTER - 1) // CLUSTER) * CLUSTER, chunks


# ---- real on-disk measurement helpers ----
kernel32.GetCompressedFileSizeW.argtypes = [w.LPCWSTR, ctypes.POINTER(w.DWORD)]
kernel32.GetCompressedFileSizeW.restype = w.DWORD


def compressed_file_size(path):
    hi = w.DWORD()
    lo = kernel32.GetCompressedFileSizeW(path, ctypes.byref(hi))
    if lo == 0xFFFFFFFF and ctypes.get_last_error() != 0:
        raise ctypes.WinError(ctypes.get_last_error())
    return (hi.value << 32) | lo


class WIN32_FIND_STREAM_DATA(ctypes.Structure):
    _fields_ = [("StreamSize", ctypes.c_longlong), ("cStreamName", ctypes.c_wchar * (260 + 36))]


kernel32.FindFirstStreamW.argtypes = [w.LPCWSTR, ctypes.c_int, ctypes.c_void_p, w.DWORD]
kernel32.FindFirstStreamW.restype = w.HANDLE
kernel32.FindNextStreamW.argtypes = [w.HANDLE, ctypes.c_void_p]
kernel32.FindClose.argtypes = [w.HANDLE]


def streams(path):
    data = WIN32_FIND_STREAM_DATA()
    h = kernel32.FindFirstStreamW(path, 0, ctypes.byref(data), 0)
    if h in (None, w.HANDLE(-1).value, -1):
        return []
    out = [(data.cStreamName, data.StreamSize)]
    while kernel32.FindNextStreamW(h, ctypes.byref(data)):
        out.append((data.cStreamName, data.StreamSize))
    kernel32.FindClose(h)
    return out


class FILE_STANDARD_INFO(ctypes.Structure):
    _fields_ = [("AllocationSize", ctypes.c_longlong), ("EndOfFile", ctypes.c_longlong),
                ("NumberOfLinks", w.DWORD), ("DeletePending", w.BOOLEAN), ("Directory", w.BOOLEAN)]


class FILE_ID_INFO(ctypes.Structure):
    _fields_ = [("VolumeSerialNumber", ctypes.c_ulonglong), ("FileId", ctypes.c_ubyte * 16)]


kernel32.CreateFileW.argtypes = [w.LPCWSTR, w.DWORD, w.DWORD, ctypes.c_void_p, w.DWORD, w.DWORD, w.HANDLE]
kernel32.CreateFileW.restype = w.HANDLE
kernel32.GetFileInformationByHandleEx.argtypes = [w.HANDLE, ctypes.c_int, ctypes.c_void_p, w.DWORD]
kernel32.GetFileAttributesW.argtypes = [w.LPCWSTR]
kernel32.GetFileAttributesW.restype = w.DWORD
kernel32.CloseHandle.argtypes = [w.HANDLE]
GENERIC_READ = 0x80000000
GENERIC_WRITE = 0x40000000
FILE_WRITE_ATTRIBUTES = 0x100
FILE_READ_ATTRIBUTES = 0x80
SHARES = 7
OPEN_EXISTING = 3
INVALID = w.HANDLE(-1).value


def open_handle(path, access=GENERIC_READ):
    h = kernel32.CreateFileW(path, access, SHARES, None, OPEN_EXISTING, 0, None)
    if h == INVALID or h is None:
        raise ctypes.WinError(ctypes.get_last_error())
    return h


def std_info(path, stream=None):
    p = path if stream is None else path + ":" + stream
    h = open_handle(p, FILE_READ_ATTRIBUTES if stream is None else GENERIC_READ)
    try:
        info = FILE_STANDARD_INFO()
        if not kernel32.GetFileInformationByHandleEx(h, 1, ctypes.byref(info), ctypes.sizeof(info)):
            raise ctypes.WinError(ctypes.get_last_error())
        return info.AllocationSize, info.EndOfFile
    finally:
        kernel32.CloseHandle(h)


def file_id(path):
    h = open_handle(path, FILE_READ_ATTRIBUTES)
    try:
        info = FILE_ID_INFO()
        if not kernel32.GetFileInformationByHandleEx(h, 18, ctypes.byref(info), ctypes.sizeof(info)):
            raise ctypes.WinError(ctypes.get_last_error())
        return info.VolumeSerialNumber, bytes(info.FileId).hex()
    finally:
        kernel32.CloseHandle(h)


def attributes(path):
    return kernel32.GetFileAttributesW(path)


def timed(fn, *a, repeat=1):
    t = time.perf_counter()
    for _ in range(repeat):
        r = fn(*a)
    return r, (time.perf_counter() - t) / repeat
