"""Cumulative effect over the 4,000-commit k=1 history (250-commit windows) + per-segment slope."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
s = json.load(open(os.path.join(HERE, 'results', 'summary.json')))
h = s['hist_k1_4000']
tot = {}
for v in ('base', 'resume'):
    miss = wall = com_wall = com_miss = hdr = 0.0
    for up in sorted(int(k) for k in h if k != 'final'):
        r = h[str(up)][v]
        miss += 250 * (r['begin']['miss_ms'] + r['commit']['miss_ms'] + r['set_miss_ms'])
        wall += 250 * (r['begin']['wall_ms'] + r['commit']['wall_ms'] + r['set_wall_ms'])
        com_wall += 250 * r['commit']['wall_ms']
        com_miss += 250 * r['commit']['miss_ms']
        hdr += 250 * (r['begin']['headers'] + r['commit']['headers'])
    tot[v] = {'miss_path_s': miss / 1e3, 'txn_wall_s': wall / 1e3, 'commit_wall_s': com_wall / 1e3,
              'commit_miss_s': com_miss / 1e3, 'headers_parsed_M': hdr / 1e6}
print(json.dumps(tot, indent=1))
last = h['4000']
for v in ('base', 'resume'):
    r = last[v]
    print(v, 'last window: begin %.1f ms (miss %.2f), commit %.1f ms (miss %.2f), commit misses %.1f' % (
        r['begin']['wall_ms'], r['begin']['miss_ms'], r['commit']['wall_ms'], r['commit']['miss_ms'], r['commit']['miss']))
# segments per window are not printed by the bench; 12 segments at 4000 commits (bytes = 51.6 MB / 4 MiB)
out = {'cumulative': tot, 'last_window': last}
json.dump(out, open(os.path.join(HERE, 'results', 'longrun.json'), 'w'), indent=1)
