"""Can a sealed segment be compressed in place while GyldanDB-like mappings exist?

Uses copies of one real sealed 4 MiB segment. For each mode (lznt1, xpress4k/8k/16k, lzx):
  1. another process holds a read-only mapping (a reader process),
  2. another process holds a read-write section/view (the writer's old frontier mapping),
  3. this process holds a read-only mapping (the seal job's image mapping),
  4. no mapping.
Records the Win32 error, then checks logical bytes, length, file id, size on disk,
and that later read-only attribute setting / read-write open / mapping keep it compressed.
"""
import hashlib, json, mmap, os, shutil, stat, subprocess, sys, time
import ntcodec as nc
import fsctl

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..', '..', 'empirical', 'dbs', 'g_hist_k1_c4000_sdefault', '.gyldan')
SRC = os.path.normpath(SRC)
seg = sorted(f for f in os.listdir(SRC) if '.s0' in f)[4]
WORK = os.path.join(HERE, 'work', 'feas')
os.makedirs(WORK, exist_ok=True)

CHILD = r'''
import mmap, sys
p, mode = sys.argv[1], sys.argv[2]
f = open(p, 'rb' if mode == 'ro' else 'r+b')
m = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ if mode == 'ro' else mmap.ACCESS_WRITE)
s = 0
for i in range(0, len(m), 4096):
    s += m[i]
print('ready', flush=True)
sys.stdin.readline()
'''


def sha(p):
    with open(p, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()


def sha_mapped(p):
    with open(p, 'rb') as f:
        m = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
        h = hashlib.sha256(m[:]).hexdigest()
        m.close()
        return h


def fresh(mode):
    dst = os.path.join(WORK, f'{mode}.gyldan')
    if os.path.exists(dst):
        os.chmod(dst, stat.S_IWRITE)
        os.remove(dst)
    shutil.copyfile(os.path.join(SRC, seg), dst)
    return dst


def holder(path, mode):
    p = subprocess.Popen([sys.executable, '-c', CHILD, path, mode], stdin=subprocess.PIPE,
                         stdout=subprocess.PIPE, text=True)
    assert p.stdout.readline().strip() == 'ready'
    return p


def release(p):
    p.stdin.write('\n'); p.stdin.flush(); p.wait()


results = {"segment": seg}
ref = sha(os.path.join(SRC, seg))
for mode in ['lznt1', 'xpress4k', 'xpress8k', 'xpress16k', 'lzx']:
    r = {}
    path = fresh(mode)
    fid = nc.file_id(path)
    # 1/2: other process mappings
    for hold in ('ro', 'rw'):
        p = holder(path, hold)
        err = fsctl.compress_file(path, mode)
        r[f'err_with_other_process_{hold}_mapping'] = err
        r[f'size_on_disk_after_{hold}_attempt'] = nc.compressed_file_size(path)
        release(p)
        if err == 0:
            # undo for the next attempt so each case starts uncompressed
            path = fresh(mode)
    # 3: same-process read-only mapping (seal job image)
    f = open(path, 'rb')
    m = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
    _ = sum(m[i] for i in range(0, len(m), 4096))
    err = fsctl.compress_file(path, mode)
    r['err_with_same_process_ro_mapping'] = err
    m.close(); f.close()
    if err == 0:
        path = fresh(mode)
    # 4: no mapping
    t = time.perf_counter()
    err = fsctl.compress_file(path, mode)
    r['err_no_mapping'] = err
    r['compress_seconds'] = round(time.perf_counter() - t, 4)
    r['logical_length'] = os.path.getsize(path)
    r['size_on_disk'] = nc.compressed_file_size(path)
    r['allocation_main_stream'] = nc.std_info(path)[0]
    r['streams'] = nc.streams(path)
    r['attributes_hex'] = hex(nc.attributes(path))
    r['file_id_unchanged'] = nc.file_id(path) == fid
    r['bytes_identical_read'] = sha(path) == ref
    r['bytes_identical_mapped'] = sha_mapped(path) == ref
    # GyldanDB later opens read_write (GENERIC_READ|GENERIC_WRITE|FILE_WRITE_ATTRIBUTES) and sets READONLY
    h = nc.open_handle(path, nc.GENERIC_READ | nc.GENERIC_WRITE | nc.FILE_WRITE_ATTRIBUTES)
    nc.kernel32.CloseHandle(h)
    os.chmod(path, stat.S_IREAD)
    r['size_on_disk_after_rw_open_and_readonly'] = nc.compressed_file_size(path)
    # a reader maps it after compression
    p = holder(path, 'ro'); release(p)
    r['size_on_disk_after_remap'] = nc.compressed_file_size(path)
    r['bytes_identical_after_all'] = sha_mapped(path) == ref
    results[mode] = r
    print(mode, json.dumps(r))

json.dump(results, open(os.path.join(HERE, 'feasibility.json'), 'w'), indent=1)
