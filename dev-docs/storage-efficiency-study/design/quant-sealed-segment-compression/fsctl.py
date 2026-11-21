"""In-place filesystem compression of one file via DeviceIoControl (what compact.exe does)."""
import ctypes
import ctypes.wintypes as w
from ntcodec import kernel32, open_handle, GENERIC_READ, GENERIC_WRITE, FILE_WRITE_ATTRIBUTES

kernel32.DeviceIoControl.argtypes = [w.HANDLE, w.DWORD, ctypes.c_void_p, w.DWORD, ctypes.c_void_p, w.DWORD,
                                     ctypes.POINTER(w.DWORD), ctypes.c_void_p]
kernel32.DeviceIoControl.restype = w.BOOL

FSCTL_SET_COMPRESSION = 0x9C040
FSCTL_SET_EXTERNAL_BACKING = 0x9030C
FSCTL_DELETE_EXTERNAL_BACKING = 0x90314
COMPRESSION_FORMAT_DEFAULT = 1
WOF_ALGO = {"xpress4k": 0, "lzx": 1, "xpress8k": 2, "xpress16k": 3}


class WofInput(ctypes.Structure):
    _fields_ = [("WofVersion", w.ULONG), ("WofProvider", w.ULONG),
                ("FileVersion", w.ULONG), ("Algorithm", w.ULONG), ("Flags", w.ULONG)]


def set_lznt1(path, handle=None):
    h = handle or open_handle(path, GENERIC_READ | GENERIC_WRITE)
    try:
        fmt = w.USHORT(COMPRESSION_FORMAT_DEFAULT)
        ret = w.DWORD()
        if not kernel32.DeviceIoControl(h, FSCTL_SET_COMPRESSION, ctypes.byref(fmt), 2, None, 0,
                                        ctypes.byref(ret), None):
            return ctypes.get_last_error()
        return 0
    finally:
        if handle is None:
            kernel32.CloseHandle(h)


def set_wof(path, algo, handle=None):
    h = handle or open_handle(path, GENERIC_READ | GENERIC_WRITE)
    try:
        inp = WofInput(1, 2, 1, WOF_ALGO[algo], 0)
        ret = w.DWORD()
        if not kernel32.DeviceIoControl(h, FSCTL_SET_EXTERNAL_BACKING, ctypes.byref(inp), ctypes.sizeof(inp),
                                        None, 0, ctypes.byref(ret), None):
            return ctypes.get_last_error()
        return 0
    finally:
        if handle is None:
            kernel32.CloseHandle(h)


def compress_file(path, mode, handle=None):
    if mode == "lznt1":
        return set_lznt1(path, handle)
    return set_wof(path, mode, handle)
