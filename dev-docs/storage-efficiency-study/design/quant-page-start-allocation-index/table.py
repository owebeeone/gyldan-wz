import json, glob, sys
rows = [json.load(open(p)) for p in sorted(glob.glob('out_*.json'))]
keys = ['ctx_private_mib','ctx_faults','ctx_ctor_ms','ctx_dtor_ms','clear_ms_per_segment','cold_tail_lookup_freshmap_ms_sum','cold_tail_lookup_warmmap_ms_sum','cold_tail_faults','hit_random_ns','hit_hot_ns','hit_steps_mean','hit_steps_max','reg_ns_per_record','reg_stores_last200gens','records_last200gens','verify_mismatch']
for r in rows:
    print(f"\n== {r['label']}: {r['segments']} seg x {r['capacity']>>20} MiB, records {r['records']}, used {r['used_bytes']/2**20:.1f} MiB, maxgen {r['max_generation']}, hdr/page mean {r['headers_per_page_mean']} p99 {r['headers_per_page_p99']} max {r['headers_per_page_max']}, maxgap {r['max_zero_word_gap']}")
    names = list(r['idx'].keys())
    print('%-34s' % 'metric' + ''.join('%15s' % n for n in names))
    for k in keys:
        print('%-34s' % k + ''.join('%15s' % (r['idx'][n].get(k,'-')) for n in names))
