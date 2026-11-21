"""Summarize bench outputs (results/timing_*.txt, results/counts_*.txt) into results/summary.json.

Reads only files in this folder. Medians across repetitions per variant.
"""
import json
import pathlib
import re
import statistics as st

here = pathlib.Path(__file__).parent
res = here / 'results'

num = r'([0-9.]+)'
pat = {
    'populate_put_us': re.compile(r'populate: .* put ' + num + r' us/row'),
    'writer_get_us': re.compile(r'reads\[writer-ctx\]: get on one view ' + num),
    'writer_latest_get_us': re.compile(r'reads\[writer-ctx\]: .*latest\(\)\+get ' + num),
    'reader_get_us': re.compile(r'reads\[reader-ctx\]: get on one view ' + num),
    'reader_latest_get_us': re.compile(r'reads\[reader-ctx\]: .*latest\(\)\+get ' + num),
    'small_begin_us': re.compile(r'small-commit: begin median ' + num),
    'small_put_us': re.compile(r'small-commit: .*put median ' + num),
    'small_commit_us': re.compile(r'small-commit: .*commit median ' + num),
}
mark_pat = re.compile(r'mark: segment (\d+) next_free (\d+)')


def parse(path):
    out = {}
    cur = None
    for line in path.read_text(encoding='utf-8-sig', errors='replace').splitlines():
        m = re.match(r'===== (\S+)', line)
        if m:
            cur = m.group(1)
            out.setdefault(cur, {})
            continue
        if cur is None:
            continue
        for k, p in pat.items():
            mm = p.search(line)
            if mm:
                out[cur].setdefault(k, []).append(float(mm.group(1)))
        mm = mark_pat.search(line)
        if mm:
            out[cur]['mark'] = [int(mm.group(1)), int(mm.group(2))]
        if line.strip().startswith('counters/'):
            label, rest = line.strip()[len('counters/'):].split(':', 1)
            vals = dict((a, float(b)) for a, b in re.findall(r'(\w+)=([0-9.]+)', rest))
            out[cur].setdefault('counters', {})[label] = vals
    return out


summary = {}
for f in sorted(res.glob('timing_*.txt')) + sorted(res.glob('counts_*.txt')):
    data = parse(f)
    agg = {}
    for v, d in data.items():
        a = {}
        for k, xs in d.items():
            if k in ('mark', 'counters'):
                a[k] = xs
            else:
                a[k] = {'median': st.median(xs), 'all': xs}
        agg[v] = a
    base = agg.get('before') or agg.get('cnt0')
    if base:
        for v, a in agg.items():
            for k in ('reader_get_us', 'reader_latest_get_us', 'writer_get_us', 'small_put_us',
                      'populate_put_us'):
                if k in a and k in base:
                    a[k]['vs_before'] = round(a[k]['median'] / base[k]['median'], 3)
    summary[f.name] = agg

(res / 'summary.json').write_text(json.dumps(summary, indent=1), encoding='utf-8')
for fname, agg in summary.items():
    print('==', fname)
    for v, a in agg.items():
        row = []
        for k in ('reader_get_us', 'reader_latest_get_us', 'writer_get_us', 'small_put_us',
                  'populate_put_us', 'small_commit_us', 'small_begin_us'):
            if k in a:
                row.append(f"{k.replace('_us','')}={a[k]['median']:.2f}"
                           + (f"({a[k]['vs_before']})" if 'vs_before' in a[k] else ''))
        print(f'  {v:8s} ' + ' '.join(row))
