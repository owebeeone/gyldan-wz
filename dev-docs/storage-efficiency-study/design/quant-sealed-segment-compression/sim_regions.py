"""Per-commit attribution of on-disk bytes under filesystem compression.

1. For each segment file, model per-unit/per-chunk stored bytes with the real Windows codecs
   (ntcodec.py: LZNT1 64 KiB units with cluster rounding; WOF XPRESS-Huffman 4/8/16 KiB chunks
   packed + 4 B chunk-table entry) and validate file totals against the real FSCTL results
   (real.json from measure_real.py).
2. Using the generation-descriptor chain (empirical/layout.py), take the byte range each
   generation occupies and attribute stored bytes to it pro rata by overlap with each
   unit/chunk. This gives the steady-state per-commit cost once the segment holding the
   commit is sealed and compressed (sealing does not change body bytes: seal touches only the
   header, segment_protocol.h:8-25).
Output: sim.json
"""
import json, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
EMP = os.path.normpath(os.path.join(HERE, '..', '..', 'empirical'))
sys.path.insert(0, EMP)
import layout  # noqa: E402
import ntcodec as nc  # noqa: E402

MODELS = {'lznt1': 65536, 'xpress4k': 4096, 'xpress8k': 8192, 'xpress16k': 16384}
real = json.load(open(os.path.join(HERE, 'real.json')))
RES = os.path.join(EMP, 'results')


def chunk_costs(data):
    out = {'lznt1': nc.lznt1_unit_list(data, 65536)}
    for m in ('xpress4k', 'xpress8k', 'xpress16k'):
        out[m] = [c + 4 for c in nc.wof_chunk_list(data, MODELS[m])]
    return out


def attribute(costs, chunk, lo, hi):
    """Stored bytes attributable to file byte range [lo, hi)."""
    total = 0.0
    first, last = lo // chunk, (hi - 1) // chunk
    for i in range(first, last + 1):
        a, b = i * chunk, (i + 1) * chunk
        ov = min(b, hi) - max(a, lo)
        if ov > 0:
            total += costs[i] * ov / chunk
    return total


def gen_ranges(unit):
    """generation -> list of (segment, lo, hi) file byte ranges (linear, crossing segments)."""
    cap = unit.capacity()
    chain = unit.chain()
    rows = {}
    for newer, older in zip(chain, chain[1:]):
        s0, o0 = older['mark_segment'], older['mark_offset']
        s1, o1 = newer['mark_segment'], newer['mark_offset']
        parts = []
        if s0 == s1:
            parts.append((s0, o0, o1))
        else:
            # older mark to end of its segment is seal tail (unused); new allocations start at 4096
            parts.append((s0, o0, cap))
            for s in range(s0 + 1, s1):
                parts.append((s, 4096, cap))
            parts.append((s1, 4096, o1))
        rows[newer['number']] = parts
    return rows


def analyse(db, groups):
    u = layout.units(os.path.join(EMP, 'dbs', db))[0]
    t = time.perf_counter()
    costs = {s: chunk_costs(u.data(s)) for s in sorted(u.segments)}
    sim_s = time.perf_counter() - t
    # validation against the real filesystem result
    files = real.get(db, {}).get('files', [])
    val = {}
    for m in MODELS:
        sim_tot = 0; real_tot = 0
        for s, f in zip(sorted(u.segments), files):
            st = sum(costs[s][m])
            if m != 'lznt1':
                st = (st + 4095) // 4096 * 4096
            sim_tot += st; real_tot += f[m]
        val[m] = {'sim': sim_tot, 'real': real_tot, 'sim_over_real': round(sim_tot / real_tot, 4) if real_tot else None}
    ranges = gen_ranges(u)
    out = {'validation_whole_files': val, 'sim_seconds': round(sim_s, 2), 'groups': {}}
    for name, (g_from, g_to, divisor) in groups.items():
        raw = 0; stored = {m: 0.0 for m in MODELS}
        for g in range(g_from, g_to + 1):
            for (s, lo, hi) in ranges[g]:
                raw += hi - lo
                for m, ch in MODELS.items():
                    stored[m] += attribute(costs[s][m], ch, lo, hi)
        out['groups'][name] = {
            'generations': [g_from, g_to], 'divisor': divisor,
            'raw_bytes': raw, 'raw_per_unit': round(raw / divisor, 1),
            **{f'{m}_per_unit': round(stored[m] / divisor, 1) for m in MODELS},
            **{f'{m}_ratio': round(raw / stored[m], 2) for m in MODELS}}
    return out


def load_gen(name):
    return json.load(open(os.path.join(RES, name + '.json')))['load']['generation_after_load']


jobs = {}
for db, k in [('c_k1_p1_same_number_one', 1), ('c_k100_p1_random_number_one', 100),
              ('c_k1000_p1_random_number_batch', 1000), ('c_k10000_p1_random_number_batch', 10000)]:
    g0 = load_gen(db)
    jobs[db] = {f'update_commits_k{k}': (g0 + 1, g0 + 200, 200), f'load_k{k}_per_instance': (5, g0, k)}
# 4,000-commit history on one instance: commits are the last 4000 generations
u = layout.units(os.path.join(EMP, 'dbs', 'g_hist_k1_c4000_sdefault'))[0]
top = u.chain()[0]['number']
jobs['g_hist_k1_c4000_sdefault'] = {
    'hist_commits_1_250': (top - 3999, top - 3750, 250),
    'hist_commits_3751_4000': (top - 249, top, 250),
    'hist_all_4000': (top - 3999, top, 4000)}
# bulk insert in one transaction
for db, n in [('b_one_txn_1000_p1', 1000), ('b2_one_txn_2000_250', 2000)]:
    u = layout.units(os.path.join(EMP, 'dbs', db))[0]
    top = u.chain()[0]['number']
    jobs[db] = {f'bulk_{n}_per_instance': (top, top, n)}

result = {}
for db, groups in jobs.items():
    result[db] = analyse(db, groups)
    print(db, json.dumps(result[db]))
    json.dump(result, open(os.path.join(HERE, 'sim.json'), 'w'), indent=1)
