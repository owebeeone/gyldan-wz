"""Real NTFS measurement: copy each database's segment files, compress copies in place
with the real filesystem (FSCTL_SET_COMPRESSION = LZNT1, FSCTL_SET_EXTERNAL_BACKING = WOF),
and record size on disk (GetCompressedFileSizeW) per file. Sealed = READONLY attribute on
the source (set by protect_file at the end of seal, segment_protocol.h:20) AND a non-empty
seal record. The frontier segment is measured too but reported separately because the
candidate leaves it uncompressed.
Usage: measure_real.py out.json db1 db2 ...
"""
import json, os, shutil, stat, struct, sys, time
import ntcodec as nc
import fsctl

HERE = os.path.dirname(os.path.abspath(__file__))
DBS = os.path.normpath(os.path.join(HERE, '..', '..', 'empirical', 'dbs'))
WORK = os.path.join(HERE, 'work', 'real')
MODES = ['lznt1', 'xpress4k', 'xpress8k', 'xpress16k', 'lzx']


def seal_record(path):
    with open(path, 'rb') as f:
        hdr = f.read(4096)
    rec = hdr[160:208]  # kind header at 128 + seal_offset 32 (types.h:299); used_end-4096 at +8 (segment_header.h:53)
    return rec.count(0) != len(rec), struct.unpack_from('>Q', rec, 8)[0] + 4096


def main():
    out_path = sys.argv[1]
    result = {}
    for db in sys.argv[2:]:
        gy = os.path.join(DBS, db, '.gyldan')
        segs = sorted(f for f in os.listdir(gy) if '.s0' in f and f.endswith('.gyldan'))
        files = []
        for s in segs:
            src = os.path.join(gy, s)
            ro = bool(nc.attributes(src) & 1)
            has_seal, used_end = seal_record(src)
            files.append({"name": s[-24:], "sealed": ro and has_seal, "readonly": ro, "seal_word0": used_end,
                          "logical": os.path.getsize(src), "on_disk_before": nc.compressed_file_size(src)})
        for mode in MODES:
            d = os.path.join(WORK, mode, db)
            os.makedirs(d, exist_ok=True)
            for s, rec in zip(segs, files):
                dst = os.path.join(d, "s" + s[-10:])
                if os.path.exists(dst):
                    os.chmod(dst, stat.S_IWRITE); os.remove(dst)
                shutil.copyfile(os.path.join(gy, s), dst)
                t = time.perf_counter()
                err = fsctl.compress_file(dst, mode)
                dt = time.perf_counter() - t
                rec[mode] = nc.compressed_file_size(dst)
                rec[mode + '_s'] = round(dt, 4)
                if err:
                    rec[mode + '_err'] = err
                os.remove(dst)
            shutil.rmtree(d, ignore_errors=True)
        sealed = [f for f in files if f['sealed']]
        front = [f for f in files if not f['sealed']]
        summ = {"segments": len(files), "sealed": len(sealed),
                "logical_all": sum(f['logical'] for f in files),
                "on_disk_before_all": sum(f['on_disk_before'] for f in files),
                "sealed_logical": sum(f['logical'] for f in sealed),
                "frontier_on_disk": sum(f['on_disk_before'] for f in front)}
        for mode in MODES:
            summ[mode + '_sealed_on_disk'] = sum(f[mode] for f in sealed)
            summ[mode + '_all_if_frontier_uncompressed'] = sum(f[mode] for f in sealed) + summ['frontier_on_disk']
            summ[mode + '_all_if_everything_compressed'] = sum(f[mode] for f in files)
            summ[mode + '_mean_s_per_file'] = round(sum(f[mode + '_s'] for f in files) / len(files), 4)
        result[db] = {"files": files, "summary": summ}
        print(db, json.dumps(summ))
        json.dump(result, open(out_path, 'w'), indent=1)


if __name__ == '__main__':
    main()
