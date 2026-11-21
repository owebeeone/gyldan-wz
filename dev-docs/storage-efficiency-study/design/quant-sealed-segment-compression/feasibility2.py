"""Replays the seal job's handle sequence (segment_files.h:1349-1427, segment_protocol.h:8-25)
with a compression step inserted after sync_seal and before protect_file, on a copy of a real
sealed segment, and checks what later GyldanDB-style opens do to the compressed state.
Also isolates which operation makes WOF drop its compressed backing.
"""
import ctypes, ctypes.wintypes as w, hashlib, json, mmap, os, shutil, stat, sys, time
import ntcodec as nc
import fsctl

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.normpath(os.path.join(HERE, '..', '..', 'empirical', 'dbs', 'g_hist_k1_c4000_sdefault', '.gyldan'))
seg = sorted(f for f in os.listdir(SRC) if '.s0' in f)[4]
WORK = os.path.join(HERE, 'work', 'feas2')
os.makedirs(WORK, exist_ok=True)
ref = hashlib.sha256(open(os.path.join(SRC, seg), 'rb').read()).hexdigest()
RW = nc.GENERIC_READ | nc.GENERIC_WRITE | nc.FILE_WRITE_ATTRIBUTES


class FILE_BASIC_INFO(ctypes.Structure):
    _fields_ = [("CreationTime", ctypes.c_longlong), ("LastAccessTime", ctypes.c_longlong),
                ("LastWriteTime", ctypes.c_longlong), ("ChangeTime", ctypes.c_longlong),
                ("FileAttributes", w.DWORD)]


nc.kernel32.SetFileInformationByHandle.argtypes = [w.HANDLE, ctypes.c_int, ctypes.c_void_p, w.DWORD]
nc.kernel32.FlushFileBuffers.argtypes = [w.HANDLE]
nc.kernel32.WriteFile.argtypes = [w.HANDLE, ctypes.c_void_p, w.DWORD, ctypes.POINTER(w.DWORD), ctypes.c_void_p]
nc.kernel32.SetFilePointerEx.argtypes = [w.HANDLE, ctypes.c_longlong, ctypes.c_void_p, w.DWORD]


def set_readonly(h):
    info = FILE_BASIC_INFO()
    nc.kernel32.GetFileInformationByHandleEx(h, 0, ctypes.byref(info), ctypes.sizeof(info))
    info.FileAttributes |= 1
    ok = nc.kernel32.SetFileInformationByHandle(h, 0, ctypes.byref(info), ctypes.sizeof(info))
    return ok


def fresh(name):
    dst = os.path.join(WORK, name)
    if os.path.exists(dst):
        os.chmod(dst, stat.S_IWRITE); os.remove(dst)
    shutil.copyfile(os.path.join(SRC, seg), dst)
    return dst


def ondisk(p):
    return nc.compressed_file_size(p)


out = {}
for mode in ['lznt1', 'xpress8k', 'xpress16k', 'lzx']:
    r = {}
    # --- A: seal-job order: rw handle, ro map, (write seal hdr + flush), compress, set READONLY, close
    p = fresh(f'A_{mode}.gyldan')
    fid = nc.file_id(p)
    h = nc.open_handle(p, RW)
    f = open(p, 'rb'); m = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
    # write the same 48 bytes back at the seal offset (kind header from 128, seal 32 into it)
    seal_at = 128 + 32
    buf = open(p, 'rb').read()[seal_at:seal_at + 48]
    nc.kernel32.SetFilePointerEx(h, seal_at, None, 0)
    n = w.DWORD(); cbuf = ctypes.create_string_buffer(buf, 48)
    nc.kernel32.WriteFile(h, cbuf, 48, ctypes.byref(n), None)
    nc.kernel32.FlushFileBuffers(h)
    t = time.perf_counter()
    r['A_compress_err'] = fsctl.compress_file(p, mode, handle=h)
    r['A_compress_s'] = round(time.perf_counter() - t, 4)
    r['A_after_compress'] = ondisk(p)
    r['A_flush_after_ok'] = bool(nc.kernel32.FlushFileBuffers(h))
    r['A_after_flush'] = ondisk(p)
    r['A_set_readonly_ok'] = bool(set_readonly(h))
    r['A_after_readonly'] = ondisk(p)
    nc.kernel32.CloseHandle(h); m.close(); f.close()
    r['A_after_close'] = ondisk(p)
    # later: attach of a sealed segment opens GENERIC_READ and maps read-only (segment_files.h:369-401)
    h2 = nc.open_handle(p, nc.GENERIC_READ)
    f = open(p, 'rb'); m = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
    r['A_bytes_identical'] = hashlib.sha256(m[:]).hexdigest() == ref
    m.close(); f.close(); nc.kernel32.CloseHandle(h2)
    r['A_after_ro_attach'] = ondisk(p)
    r['A_length'] = os.path.getsize(p)
    r['A_file_id_unchanged'] = nc.file_id(p) == fid
    r['A_attr'] = hex(nc.attributes(p))
    # a read-write open of a READONLY file must fail (so no later writer open can decompress)
    try:
        nc.open_handle(p, RW); r['A_rw_open_of_readonly'] = 'opened'
    except OSError as e:
        r['A_rw_open_of_readonly'] = f'refused winerror {e.winerror}'

    # --- B: isolate triggers on a compressed, not-read-only file
    p = fresh(f'B_{mode}.gyldan')
    fsctl.compress_file(p, mode)
    r['B_compressed'] = ondisk(p)
    h = nc.open_handle(p, RW); nc.kernel32.CloseHandle(h)
    r['B_after_rw_open_close'] = ondisk(p)
    h = nc.open_handle(p, nc.FILE_READ_ATTRIBUTES | nc.FILE_WRITE_ATTRIBUTES)
    r['B_readonly_via_attr_handle_ok'] = bool(set_readonly(h)); nc.kernel32.CloseHandle(h)
    r['B_after_readonly_attr_handle'] = ondisk(p)
    out[mode] = r
    print(mode, json.dumps(r))

json.dump({"segment": seg, "results": out}, open(os.path.join(HERE, 'feasibility2.json'), 'w'), indent=1)
