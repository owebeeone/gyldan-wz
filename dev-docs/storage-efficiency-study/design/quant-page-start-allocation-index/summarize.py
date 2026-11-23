"""Combine micro-benchmark outputs (out_*.json), the live probe (live_memory.jsonl) and the
empirical agent's measured begin/commit timings into before/after estimates -> summary.json."""
import json, glob, os
E = r"E:\projects\limbo\gyldan-wz\dev-docs\storage-efficiency-study\empirical\results"
bench = {json.load(open(p))['label']: json.load(open(p)) for p in glob.glob('out_*.json')}
live = {}
for line in open('live_memory.jsonl'):
    d = json.loads(line); live[d['label']] = d
def emp(label):
    d = json.load(open(os.path.join(E, label + '.json')))
    return d
out = {}
for label, b in sorted(bench.items()):
    ix = b['idx']; d, p, bm = ix['dense8'], ix['page4k'], ix['page4k+bitmap']
    n, cap = b['segments'], b['capacity']
    row = {
        'segments': n, 'capacity_mib': cap / 2**20, 'used_mib': round(b['used_bytes'] / 2**20, 1),
        'index_bytes_per_context': {'dense': n * cap, 'page4k': n * cap // 1024, 'page4k+bitmap': n * (cap // 1024 + cap // 64)},
        'ctx_ctor_ms': {'dense': d['ctx_ctor_ms'], 'page4k': p['ctx_ctor_ms'], 'bitmap': bm['ctx_ctor_ms']},
        'ctx_dtor_ms': {'dense': d['ctx_dtor_ms'], 'page4k': p['ctx_dtor_ms'], 'bitmap': bm['ctx_dtor_ms']},
        'cold_tail_lookup_all_segments_ms': {'dense': d['cold_tail_lookup_freshmap_ms_sum'], 'page4k': p['cold_tail_lookup_freshmap_ms_sum'], 'bitmap': bm['cold_tail_lookup_freshmap_ms_sum']},
        'hit_hot_ns': {k: ix[k]['hit_hot_ns'] for k in ix}, 'hit_random_ns': {k: ix[k]['hit_random_ns'] for k in ix},
        'page4k_steps_mean_max': (p['hit_steps_mean'], p['hit_steps_max']),
        'headers_per_page_mean_max': (b['headers_per_page_mean'], b['headers_per_page_max']),
        'registration_stores_per_commit_last200': {'dense': d['reg_stores_last200gens'] / 200, 'page4k': p['reg_stores_last200gens'] / 200, 'bitmap': bm['reg_stores_last200gens'] / 200} if b['max_generation'] > 200 else None,
        'registration_stores_total': {'dense': d['reg_stores_total'], 'page4k': p['reg_stores_total'], 'bitmap': bm['reg_stores_total']},
        'verify_mismatch': {k: ix[k].get('verify_mismatch') for k in ix},
    }
    if label in live:
        L = live[label]
        row['live'] = {'reader_open_private_mib': L['opened'][0] - L['base'][0],
                       'writer_txn_private_delta_mib': [s['txn_private_delta_mib'] for s in L['begin_rollback']],
                       'writer_txn_faults': [s['begin_faults'] for s in L['begin_rollback']],
                       'begin_ms': [s['begin_ms'] for s in L['begin_rollback']] + [L['commit_cycle']['begin_ms']],
                       'commit_ms': L['commit_cycle']['commit_ms'], 'rollback_ms': [s['rollback_ms'] for s in L['begin_rollback']]}
        row['live']['writer_txn_private_after_page4k_mib_est'] = round(min(row['live']['writer_txn_private_delta_mib']) - n * cap / 2**20 + n * cap / 1024 / 2**20, 2)
    out[label] = row
json.dump(out, open('summary.json', 'w'), indent=1)
for k, v in out.items():
    print(k, json.dumps({x: v[x] for x in ('segments', 'used_mib', 'ctx_ctor_ms', 'ctx_dtor_ms', 'cold_tail_lookup_all_segments_ms')}))
    if 'live' in v: print('   live', json.dumps(v['live']))
    if v['registration_stores_per_commit_last200']: print('   reg/commit', v['registration_stores_per_commit_last200'])
