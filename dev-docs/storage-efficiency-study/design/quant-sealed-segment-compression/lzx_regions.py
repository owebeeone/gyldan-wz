"""LZX (WOF) per-commit estimate. ntdll has no LZX encoder, so the exact chunk model used in
sim_regions.py is not available. Instead the byte range of each workload group is written,
contiguously, to a synthetic file, compressed for real with WOF LZX and WOF XPRESS16K, and the
LZX/XPRESS16K size ratio of that file is applied to the exact XPRESS16K attribution from sim.json.
"""
import json, os, shutil, stat, sys
HERE = os.path.dirname(os.path.abspath(__file__))
EMP = os.path.normpath(os.path.join(HERE, '..', '..', 'empirical'))
sys.path.insert(0, EMP)
import layout  # noqa: E402
import ntcodec as nc  # noqa: E402
import fsctl  # noqa: E402


def gen_ranges(unit):
    """Same as sim_regions.gen_ranges (copied: sim_regions runs its jobs at import)."""
    cap = unit.capacity()
    chain = unit.chain()
    rows = {}
    for newer, older in zip(chain, chain[1:]):
        s0, o0 = older['mark_segment'], older['mark_offset']
        s1, o1 = newer['mark_segment'], newer['mark_offset']
        if s0 == s1:
            parts = [(s0, o0, o1)]
        else:
            parts = [(s0, o0, cap)] + [(s, 4096, cap) for s in range(s0 + 1, s1)] + [(s1, 4096, o1)]
        rows[newer['number']] = parts
    return rows


sim = json.load(open(os.path.join(HERE, 'sim.json')))
WORK = os.path.join(HERE, 'work', 'lzx')
os.makedirs(WORK, exist_ok=True)
out = {}
for db, info in sim.items():
    u = layout.units(os.path.join(EMP, 'dbs', db))[0]
    ranges = gen_ranges(u)
    for name, g in info['groups'].items():
        g0, g1 = g['generations']
        body = bytearray()
        for gen in range(g0, g1 + 1):
            for (s, lo, hi) in ranges[gen]:
                body += u.data(s)[lo:hi]
        res = {}
        for mode in ('xpress16k', 'lzx'):
            p = os.path.join(WORK, f'{name}_{mode}.bin')
            if os.path.exists(p):
                os.chmod(p, stat.S_IWRITE); os.remove(p)
            with open(p, 'wb') as f:
                f.write(body)
            fsctl.compress_file(p, mode)
            res[mode] = nc.compressed_file_size(p)
            os.remove(p)
        ratio = res['lzx'] / res['xpress16k']
        est = g['xpress16k_per_unit'] * ratio
        out[name] = {'synthetic_bytes': len(body), 'synthetic_xpress16k': res['xpress16k'], 'synthetic_lzx': res['lzx'],
                     'lzx_over_x16k': round(ratio, 3), 'lzx_per_unit_est': round(est, 1),
                     'lzx_ratio_est': round(g['raw_per_unit'] / est, 2)}
        print(name, json.dumps(out[name]))
json.dump(out, open(os.path.join(HERE, 'lzx_regions.json'), 'w'), indent=1)
