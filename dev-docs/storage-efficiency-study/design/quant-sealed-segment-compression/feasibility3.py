"""Writer-process state at seal time: the segment's long-lived read_write handle and its
PAGE_READWRITE section view (attach_locked, segment_files.h:385-401, later VirtualProtect'ed
read-only) are still open, plus the seal job's fresh read_write handle and read-only image
mapping (segment_files.h:1356-1369). Compress through the seal job handle, set READONLY,
close everything, re-open read-only and map. Does the compressed state survive?"""
import hashlib, json, mmap, os, shutil, stat
import ntcodec as nc
import fsctl
from feasibility2 import set_readonly, SRC, seg, ref, RW  # noqa (feasibility2 runs at import; acceptable: copies only)

WORK = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'work', 'feas3')
os.makedirs(WORK, exist_ok=True)
out = {}
for mode in ['lznt1', 'xpress16k', 'lzx']:
    p = os.path.join(WORK, mode + '.gyldan')
    if os.path.exists(p):
        os.chmod(p, stat.S_IWRITE); os.remove(p)
    shutil.copyfile(os.path.join(SRC, seg), p)
    long_f = open(p, 'r+b')                      # segment->file (read_write at attach)
    long_m = mmap.mmap(long_f.fileno(), 0, access=mmap.ACCESS_WRITE)  # segment->mapping PAGE_READWRITE
    _ = sum(long_m[i] for i in range(0, len(long_m), 4096))
    h = nc.open_handle(p, RW)                    # seal job fresh read_write handle
    img_f = open(p, 'rb'); img_m = mmap.mmap(img_f.fileno(), 0, access=mmap.ACCESS_READ)
    r = {'err': fsctl.compress_file(p, mode, handle=h), 'after_compress': nc.compressed_file_size(p)}
    r['readonly_ok'] = bool(set_readonly(h))
    r['after_readonly'] = nc.compressed_file_size(p)
    nc.kernel32.CloseHandle(h); img_m.close(); img_f.close()
    r['after_seal_job_close'] = nc.compressed_file_size(p)
    r['long_view_reads_identical'] = hashlib.sha256(long_m[:]).hexdigest() == ref
    long_m.close(); long_f.close()
    r['after_writer_close'] = nc.compressed_file_size(p)
    f = open(p, 'rb'); m = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
    r['reopen_identical'] = hashlib.sha256(m[:]).hexdigest() == ref
    m.close(); f.close()
    r['after_reopen'] = nc.compressed_file_size(p)
    out[mode] = r
    print(mode, json.dumps(r))
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'feasibility3.json'), 'w'), indent=1)
