"""Per-segment cost of one full-prefix AllocationIndex scan, from the empirical databases.

For each segment file: allocation headers (= headers parsed by a scan to the end),
zero words stepped (8-byte gap words), and index entry stores (sum over allocations of
ceil-granules of the payload, exactly AllocationIndex::insert's loop count).
Read-only over ../../../empirical/dbs; uses empirical/layout.py.
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
EMP = os.path.normpath(os.path.join(HERE, '..', '..', '..', 'empirical'))
sys.path.insert(0, EMP)
import layout  # noqa: E402

DBS = ['c_k1_p1_same_number_one', 'c_k10000_p1_random_number_batch', 'g_hist_k1_c4000_sdefault',
       'b_one_txn_1000_p1', 'b2_one_txn_2000_250', 'f_k10000']
out = {}
for name in DBS:
    path = os.path.join(EMP, 'dbs', name)
    if not os.path.isdir(path):
        continue
    rows = []
    for unit in layout.units(path):
        for seg in sorted(unit.segments):
            allocs = [a for a in unit.allocations(seg) if not a.get('anomaly')]
            if not allocs:
                continue
            gaps = sum(a['padding'] for a in allocs) // 8
            stores = sum((a['payload'] + a['size'] + 7) // 8 - a['payload'] // 8 for a in allocs)
            used = allocs[-1]['payload'] + allocs[-1]['size']
            rows.append({'segment': seg, 'headers': len(allocs), 'zero_words': gaps,
                         'stores': stores, 'used_kib': round(used / 1024, 1),
                         'mean_alloc_b': round((used - 4096) / len(allocs), 1)})
    out[name] = rows
    tot_h = sum(r['headers'] for r in rows)
    print(name, 'segments', len(rows), 'headers/seg', [r['headers'] for r in rows][:14],
          'stores/seg(k)', [round(r['stores'] / 1000) for r in rows][:14],
          'mean alloc B', [r['mean_alloc_b'] for r in rows][:6])
json.dump(out, open(os.path.join(HERE, 'full_scan_census.json'), 'w'), indent=1)
