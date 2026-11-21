"""Paired before/after ratios from results/reads_*.txt and results/writes_*.txt.

Each rep runs every variant back to back on the same pristine database, so the
per-rep ratio variant/before cancels host-level drift. Reports median of paired
ratios, and min-of-mins ratios. Also maps ratios onto the empirical try_get timings.
Writes results/summary2.json.
"""
import json
import pathlib
import re
import statistics as st

here = pathlib.Path(__file__).parent
res = here / 'results'


def parse(path, fields):
    reps = {}
    for line in path.read_text(encoding='utf-8-sig').splitlines():
        m = re.match(r'(\S+) rep(\d+) :: (.*)', line)
        if not m:
            continue
        v, rep, rest = m.group(1), int(m.group(2)), m.group(3)
        vals = {}
        for f, rx in fields.items():
            mm = re.search(rx, rest)
            if mm:
                vals[f] = float(mm.group(1))
        reps.setdefault(rep, {})[v] = vals
    return reps


def ratios(reps, field):
    out = {}
    variants = sorted({v for r in reps.values() for v in r})
    for v in variants:
        rs, absol = [], []
        for rep, row in reps.items():
            if v in row and 'before' in row and field in row[v] and field in row['before']:
                rs.append(row[v][field] / row['before'][field])
                absol.append(row[v][field])
        if rs:
            out[v] = {'median_us': round(st.median(absol), 3), 'min_us': round(min(absol), 3),
                      'paired_ratio_median': round(st.median(rs), 3),
                      'paired_ratio_range': [round(min(rs), 3), round(max(rs), 3)], 'reps': len(rs)}
    if 'before' in out:
        b = out['before']['min_us']
        for v in out:
            out[v]['min_ratio'] = round(out[v]['min_us'] / b, 3)
    return out


summary = {}
read_fields = {'get_one_view_us': r'get_one_view_us=([0-9.]+)',
               'get_one_view_min_us': r'get_one_view_us=[0-9.]+ \(min ([0-9.]+)\)',
               'latest_plus_get_us': r'latest_plus_get_us=([0-9.]+)'}
for f in sorted(res.glob('reads_*.txt')):
    reps = parse(f, read_fields)
    summary[f.stem] = {k: ratios(reps, k) for k in ('get_one_view_us', 'get_one_view_min_us',
                                                     'latest_plus_get_us')}
write_fields = {'put_us': r'put_us=([0-9.]+)', 'put_p10_us': r'put_us=[0-9.]+ \(p10 ([0-9.]+)',
                'commit_us': r'commit_us=([0-9.]+)', 'begin_us': r'begin_us=([0-9.]+)',
                'writer_ctx_get_us': r'writer_ctx_get_us=([0-9.]+)'}
for f in sorted(res.glob('writes_*.txt')):
    reps = parse(f, write_fields)
    summary[f.stem] = {k: ratios(reps, k) for k in write_fields}

# Map onto measured try_get (empirical f_reads, reader context, fresh view per call).
emp = {'100 instances': 51.85, '1k instances': 61.58, '10k instances': 93.68}
size_for = {'100 instances': 'reads_10', '1k instances': 'reads_7000', '10k instances': 'reads_70000'}
proj = {}
for label, before in emp.items():
    key = size_for[label]
    if key in summary and 'ABC' in summary[key]['latest_plus_get_us']:
        r = summary[key]['latest_plus_get_us']['ABC']['paired_ratio_median']
        rab = summary[key]['latest_plus_get_us'].get('AB', {}).get('paired_ratio_median')
        proj[label] = {'try_get_before_us': before, 'ratio_ABC': r,
                       'try_get_after_ABC_us': round(before * r, 1),
                       'ratio_AB': rab, 'try_get_after_AB_us': round(before * rab, 1) if rab else None,
                       'proxy': key + ' latest()+get'}
summary['try_get_projection'] = proj

(res / 'summary2.json').write_text(json.dumps(summary, indent=1), encoding='utf-8')
for k, v in summary.items():
    print('==', k)
    if k == 'try_get_projection':
        for lab, p in v.items():
            print(' ', lab, p)
        continue
    for field, table in v.items():
        print('  ', field)
        for var, row in table.items():
            print('     %-8s med=%8.3f min=%8.3f paired=%.3f %s min_ratio=%.3f' % (
                var, row['median_us'], row['min_us'], row['paired_ratio_median'],
                row['paired_ratio_range'], row.get('min_ratio', 0)))
