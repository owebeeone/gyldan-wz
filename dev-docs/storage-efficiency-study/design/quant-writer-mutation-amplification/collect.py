"""Aggregate all run files into results/summary.json (median over repetitions)."""
import json, glob, statistics, collections
out = {}
for f in ['results/runs.jsonl', 'results/runs_big.jsonl', 'results/runs_native.jsonl', 'results/runs_ablation.jsonl', 'results/runs_native_4000.jsonl']:
    try:
        rows = [json.loads(l) for l in open(f, encoding='utf-8') if '"r":}' not in l]
    except FileNotFoundError:
        continue
    g = collections.defaultdict(list)
    for r in rows:
        g[(r['args'], r['variant'])].append(r['r'])
    sec = {}
    for (args, v), L in sorted(g.items()):
        x = L[0]
        med = lambda k: statistics.median(y[k] for y in L)
        if x['mode'] == 'update':
            pc = lambda k: statistics.median(y['per_commit'][k] for y in L)
            d = {'reps': len(L), 'total_ms': med('total_ms'), 'begin_ms': med('begin_ms'), 'set_ms': med('set_ms'),
                 'commit_ms': med('commit_ms'), 'bpt_ms': pc('bpt_ms'),
                 'dir_find': pc('dir_find'), 'dir_open': pc('dir_open'), 'mut_get_dir': pc('mut_get_dir'),
                 'ctx_get': pc('ctx_get'), 'mut_set': pc('mut_set'), 'mirror_load': pc('dir_mirror_load'),
                 'copy_field_ops': pc('dir_copy_field_ops'), 'bpt_image': pc('bpt_image'),
                 'allocs': pc('allocs'), 'alloc_payload_bytes': pc('alloc_bytes'),
                 'load_ms_per_instance': med('load_ms_per_instance')}
        else:
            cc = lambda k: statistics.median(y['commit_per_instance'][k] for y in L)
            d = {'reps': len(L), 'total_ms_per_instance': med('total_ms_per_instance'),
                 'commit_ms_per_instance': med('commit_ms_per_instance'), 'bpt_ms': cc('bpt_ms'),
                 'dir_find': cc('dir_find'), 'mut_get_dir': cc('mut_get_dir'), 'mirror_load': cc('dir_mirror_load'),
                 'allocs': cc('allocs'), 'alloc_payload_bytes': cc('alloc_bytes')}
        d['alloc_seq_hashes'] = sorted({y['alloc_seq_hash'] for y in L})
        d['content_hashes'] = sorted({y['content_hash'] for y in L})
        sec.setdefault(args, {})[v] = d
    for args, vs in sec.items():
        hs = {h for d in vs.values() for h in d['alloc_seq_hashes']}
        cs = {h for d in vs.values() for h in d['content_hashes']}
        vs['identical_allocation_sequence_all_variants'] = len(hs) == 1
        vs['identical_content_all_variants'] = len(cs) == 1
    out[f] = sec
json.dump(out, open('results/summary.json', 'w'), indent=1)
for f, sec in out.items():
    print('==', f)
    for args, vs in sec.items():
        b = vs.get('ov_base'); 
        line = f"{args:18s} same_alloc={vs['identical_allocation_sequence_all_variants']} same_bytes={vs['identical_content_all_variants']}"
        for v in ('ov_base', 'ov_bonly', 'ov_ronly', 'ov_patch'):
            if v in vs:
                d = vs[v]
                t = d.get('total_ms', d.get('total_ms_per_instance'))
                line += f" | {v[3:]} t={t:.2f} bpt={d['bpt_ms']:.2f} mget={d['mut_get_dir']:.0f}"
                if 'commit_ms' in d: line += f" c={d['commit_ms']:.2f} b={d['begin_ms']:.2f} s={d['set_ms']:.2f}"
        print(line)
