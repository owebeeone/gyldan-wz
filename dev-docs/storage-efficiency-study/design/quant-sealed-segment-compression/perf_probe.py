"""Time costs of filesystem compression on real sealed segments (copies).

A. Codec CPU (ntdll, user mode, single thread): decompress throughput per format and unit
   size over three real sealed 4 MiB segments (history, 10k-update, bulk). Admission reads every
   used byte of a sealed segment for its CRC (segment_files.h:449-464), so a cold admit pays
   one full decompression of the segment.
B. Real filesystem: for each mode, compress a fresh copy (FSCTL), then time
   (1) first full read through a read-only mapping (what admission does), and (2) a second read.
   The first read after compression is served by the filesystem's decompression path when the
   compressor dropped the cached uncompressed pages; results are reported as measured.
C. Random 4 KiB page touches through a mapping on a freshly compressed copy (cold-ish history
   read): average time per touched page.
"""
import hashlib, json, mmap, os, random, shutil, stat, sys, time, zlib
import ntcodec as nc
import fsctl

HERE = os.path.dirname(os.path.abspath(__file__))
DBS = os.path.normpath(os.path.join(HERE, '..', '..', 'empirical', 'dbs'))
WORK = os.path.join(HERE, 'work', 'perf')
os.makedirs(WORK, exist_ok=True)
SAMPLES = [('g_hist_k1_c4000_sdefault', 5), ('c_k10000_p1_random_number_batch', 12), ('b_one_txn_1000_p1', 0)]


def seg_path(db, idx):
    gy = os.path.join(DBS, db, '.gyldan')
    return os.path.join(gy, sorted(f for f in os.listdir(gy) if '.s0' in f)[idx])


out = {'codec': {}, 'fs': {}}
for db, idx in SAMPLES:
    data = open(seg_path(db, idx), 'rb').read()
    rows = {}
    for name, fmt, unit in [('lznt1_64k', nc.FMT_LZNT1, 65536), ('xpress_huff_4k', nc.FMT_XPRESS_HUFF, 4096),
                            ('xpress_huff_8k', nc.FMT_XPRESS_HUFF, 8192), ('xpress_huff_16k', nc.FMT_XPRESS_HUFF, 16384)]:
        comp = []
        t = time.perf_counter()
        for i in range(0, len(data), unit):
            c = nc.compress(data[i:i + unit], fmt, 4096)
            comp.append((c, min(unit, len(data) - i)))
        ct = time.perf_counter() - t
        best = 1e9
        for _ in range(5):
            t = time.perf_counter()
            for c, n in comp:
                if c is not None:
                    nc.decompress(c, fmt, n)
            best = min(best, time.perf_counter() - t)
        # ctypes call overhead per unit (empty-ish call) to subtract
        rows[name] = {'compress_ms_per_4MiB_incl_ctypes': round(ct * 1e3, 2),
                      'decompress_ms_per_4MiB_incl_ctypes': round(best * 1e3, 2),
                      'decompress_MBps': round(len(data) / best / 1e6, 0), 'units': len(comp)}
    t = time.perf_counter(); zlib.crc32(data); crc_ms = (time.perf_counter() - t) * 1e3
    rows['reference_crc32_ms_per_4MiB'] = round(crc_ms, 2)
    out['codec'][db] = rows
    print(db, json.dumps(rows))

# B/C real filesystem
src = seg_path('g_hist_k1_c4000_sdefault', 5)
for mode in ['none', 'lznt1', 'xpress4k', 'xpress8k', 'xpress16k', 'lzx']:
    r = {}
    for rep in range(3):
        dst = os.path.join(WORK, f'{mode}_{rep}.gyldan')
        if os.path.exists(dst):
            os.chmod(dst, stat.S_IWRITE); os.remove(dst)
        shutil.copyfile(src, dst)
        if mode != 'none':
            fsctl.compress_file(dst, mode)
        f = open(dst, 'rb'); m = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
        t = time.perf_counter(); h1 = zlib.crc32(m[:]); t1 = time.perf_counter() - t
        t = time.perf_counter(); h2 = zlib.crc32(m[:]); t2 = time.perf_counter() - t
        m.close(); f.close()
        r.setdefault('first_full_mapped_read_ms', []).append(round(t1 * 1e3, 2))
        r.setdefault('second_full_mapped_read_ms', []).append(round(t2 * 1e3, 2))
        # C: random page touches on a new compressed copy
        dst2 = os.path.join(WORK, f'{mode}_{rep}_rand.gyldan')
        if os.path.exists(dst2):
            os.chmod(dst2, stat.S_IWRITE); os.remove(dst2)
        shutil.copyfile(src, dst2)
        if mode != 'none':
            fsctl.compress_file(dst2, mode)
        f = open(dst2, 'rb'); m = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
        pages = list(range(1, len(m) // 4096)); random.Random(rep).shuffle(pages); pages = pages[:200]
        t = time.perf_counter()
        s = 0
        for p in pages:
            s += m[p * 4096]
        tr = time.perf_counter() - t
        m.close(); f.close()
        r.setdefault('random_page_touch_us', []).append(round(tr / len(pages) * 1e6, 1))
        r['on_disk'] = nc.compressed_file_size(dst)
        os.remove(dst); os.remove(dst2)
    out['fs'][mode] = r
    print(mode, json.dumps(r))

json.dump(out, open(os.path.join(HERE, 'perf.json'), 'w'), indent=1)
