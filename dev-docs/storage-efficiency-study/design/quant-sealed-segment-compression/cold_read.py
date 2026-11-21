"""Approximate the cold-read path: read a compressed copy with FILE_FLAG_NO_BUFFERING so the
read bypasses the cache of uncompressed pages and goes through the filesystem's (NTFS LZNT1)
or the WOF filter's decompression. Reported per full 4 MiB read and per random 4 KiB read.
The device may still serve compressed clusters from its own cache, so this mostly measures
the decompression + I/O-stack cost, not media latency.
"""
import ctypes, ctypes.wintypes as w, json, os, random, shutil, stat, time, zlib
import ntcodec as nc
import fsctl

HERE = os.path.dirname(os.path.abspath(__file__))
DBS = os.path.normpath(os.path.join(HERE, '..', '..', 'empirical', 'dbs'))
WORK = os.path.join(HERE, 'work', 'cold')
os.makedirs(WORK, exist_ok=True)
k = nc.kernel32
k.VirtualAlloc.restype = ctypes.c_void_p
k.VirtualAlloc.argtypes = [ctypes.c_void_p, ctypes.c_size_t, w.DWORD, w.DWORD]
k.ReadFile.argtypes = [w.HANDLE, ctypes.c_void_p, w.DWORD, ctypes.POINTER(w.DWORD), ctypes.c_void_p]
k.SetFilePointerEx.argtypes = [w.HANDLE, ctypes.c_longlong, ctypes.c_void_p, w.DWORD]
NO_BUFFERING = 0x20000000
buf = k.VirtualAlloc(None, 1 << 20, 0x3000, 4)


def open_nobuf(p):
    h = k.CreateFileW(p, nc.GENERIC_READ, 7, None, 3, NO_BUFFERING, None)
    if h == nc.INVALID:
        raise ctypes.WinError(ctypes.get_last_error())
    return h


def read_all(h, size, block=65536):
    k.SetFilePointerEx(h, 0, None, 0)
    n = w.DWORD(); crc = 0
    for off in range(0, size, block):
        if not k.ReadFile(h, buf, block, ctypes.byref(n), None):
            raise ctypes.WinError(ctypes.get_last_error())
        crc = zlib.crc32(ctypes.string_at(buf, n.value), crc)
    return crc


def read_random(h, size, count, seed):
    pages = list(range(size // 4096)); random.Random(seed).shuffle(pages)
    n = w.DWORD()
    for p in pages[:count]:
        k.SetFilePointerEx(h, p * 4096, None, 0)
        if not k.ReadFile(h, buf, 4096, ctypes.byref(n), None):
            raise ctypes.WinError(ctypes.get_last_error())


gy = os.path.join(DBS, 'g_hist_k1_c4000_sdefault', '.gyldan')
src = os.path.join(gy, sorted(f for f in os.listdir(gy) if '.s0' in f)[5])
size = os.path.getsize(src)
ref = zlib.crc32(open(src, 'rb').read())
out = {}
for mode in ['none', 'lznt1', 'xpress4k', 'xpress8k', 'xpress16k', 'lzx']:
    dst = os.path.join(WORK, mode + '.gyldan')
    if os.path.exists(dst):
        os.chmod(dst, stat.S_IWRITE); os.remove(dst)
    shutil.copyfile(src, dst)
    if mode != 'none':
        fsctl.compress_file(dst, mode)
    r = {'full': [], 'rand4k_us': []}
    for rep in range(5):
        h = open_nobuf(dst)
        t = time.perf_counter(); crc = read_all(h, size); r['full'].append(round((time.perf_counter() - t) * 1e3, 2))
        assert crc == ref, mode
        t = time.perf_counter(); read_random(h, size, 200, rep); r['rand4k_us'].append(round((time.perf_counter() - t) / 200 * 1e6, 1))
        k.CloseHandle(h)
    r['full_ms_median'] = sorted(r['full'])[2]
    r['rand4k_us_median'] = sorted(r['rand4k_us'])[2]
    r['on_disk'] = nc.compressed_file_size(dst)
    out[mode] = r
    print(mode, json.dumps(r))
    os.remove(dst)
json.dump(out, open(os.path.join(HERE, 'cold_read.json'), 'w'), indent=1)
