"""Summarize base (today) vs resume (candidate) runs: results/runs.jsonl and results/hist.jsonl.
Writes results/summary.json. Counters are exact per-run means; wall times are noisy
(other agents' benchmarks share the machine), so miss_ms (time inside the miss path) is
the primary timing figure and wall deltas are reported as a cross-check."""
import json, os, re, statistics
HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(HERE, 'results')
KEYS = ['wall_ms', 'find', 'miss', 'miss_sealed', 'headers', 'reparsed', 'scan_stores', 'restores',
        'scan_kib', 'miss_ms', 'early_null', 'ctor', 'ctor_ms']


def lines(p):
    if not os.path.exists(p):
        return []
    out = []
    for l in open(p, encoding='utf-8'):
        l = l.strip()
        if l.startswith('{') and l.endswith('}'):
            try:
                out.append(json.loads(l))
            except json.JSONDecodeError:
                pass
    return out


runs = {}
for d in lines(os.path.join(R, 'runs.jsonl')):
    key = '%s %d' % (d['mode'], d['n'])
    runs.setdefault(key, {}).setdefault(d['variant'], []).append(d)

summary = {}
for key, by in sorted(runs.items()):
    row = {}
    phases = ['begin', 'set', 'commit', 'total'] if key.startswith('update') else ['create_per_instance', 'commit_per_instance']
    for v, ds in by.items():
        row[v] = {}
        for ph in phases:
            row[v][ph] = {k: statistics.mean(x[ph][k] for x in ds) for k in KEYS}
            row[v][ph]['wall_ms_runs'] = [round(x[ph]['wall_ms'], 3) for x in ds]
        row[v]['files'] = ds[0]['files']
        row[v]['bytes'] = ds[0]['bytes']
        row[v]['reps'] = len(ds)
    if 'base' in row and 'resume' in row:
        row['delta'] = {ph: {k: row['resume'][ph][k] - row['base'][ph][k] for k in ['wall_ms', 'headers', 'scan_stores', 'miss_ms']} for ph in phases}
        assert row['base']['bytes'] == row['resume']['bytes'], key
    summary[key] = row

hist = {}
txt = open(os.path.join(R, 'hist.jsonl'), encoding='utf-8').read() if os.path.exists(os.path.join(R, 'hist.jsonl')) else ''
for line in txt.splitlines():
    v = re.search(r'"variant":"(\w+)"', line).group(1)
    for m in re.finditer(r'\{"upto":(\d+),"begin":(\{[^}]*\}),"set":(\{[^}]*\}),"commit":(\{[^}]*\})\}', line):
        up = int(m.group(1))
        b, s, c = (json.loads(m.group(i)) for i in (2, 3, 4))
        hist.setdefault(up, {})[v] = {
            'begin': {k: b[k] for k in KEYS}, 'commit': {k: c[k] for k in KEYS}, 'set_wall_ms': s['wall_ms'],
            'set_miss_ms': s['miss_ms']}
    tail = re.search(r'"files":(\d+),"bytes":(\d+)', line)
    if tail:
        hist.setdefault('final', {})[v] = {'files': int(tail.group(1)), 'bytes': int(tail.group(2))}
summary['hist_k1_4000'] = hist
json.dump(summary, open(os.path.join(R, 'summary.json'), 'w'), indent=1)

for key, row in summary.items():
    if key == 'hist_k1_4000':
        continue
    print('==', key, 'files', row.get('base', {}).get('files'), 'bytes', row.get('base', {}).get('bytes'))
    for ph in (['begin', 'set', 'commit', 'total'] if key.startswith('update') else ['create_per_instance', 'commit_per_instance']):
        for v in ('base', 'resume'):
            if v in row:
                x = row[v][ph]
                print('  %-20s %-6s wall %8.3f ms  miss %6.2f (sealed %6.2f)  headers %9.0f  stores %10.0f  miss_ms %7.3f  early_null %.2f  walls %s' % (
                    ph, v, x['wall_ms'], x['miss'], x['miss_sealed'], x['headers'], x['scan_stores'], x['miss_ms'], x['early_null'], x['wall_ms_runs']))
print('== hist (k=1, 250-commit windows)')
for up in sorted(k for k in hist if k != 'final'):
    r = hist[up]
    def f(v):
        if v not in r:
            return ' ' * 60
        b, c = r[v]['begin'], r[v]['commit']
        return '%s beg %6.2f/%6.3f com %6.2f/%6.3f hdr %7.0f' % (v[:4], b['wall_ms'], b['miss_ms'], c['wall_ms'], c['miss_ms'], b['headers'] + c['headers'])
    print('%5d' % up, f('base'), '|', f('resume'))
print(hist.get('final'))
