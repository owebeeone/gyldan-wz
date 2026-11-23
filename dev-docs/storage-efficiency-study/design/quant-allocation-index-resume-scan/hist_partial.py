import json, re, sys
# Parse possibly-incomplete hist.jsonl lines: extract each window object.
txt = open('results/hist.jsonl', encoding='utf-8').read()
for line in txt.splitlines():
    v = re.search(r'"variant":"(\w+)"', line).group(1)
    for m in re.finditer(r'\{"upto":(\d+),"begin":(\{[^}]*\}),"set":(\{[^}]*\}),"commit":(\{[^}]*\})\}', line):
        up = int(m.group(1)); b = json.loads(m.group(2)); c = json.loads(m.group(4))
        print(v, up, 'begin %.2f ms miss %.1f(sealed %.1f) hdr %.0f miss_ms %.3f ctor %.1f | commit %.2f ms miss %.1f(sealed %.1f) hdr %.0f miss_ms %.3f' % (
            b['wall_ms'], b['miss'], b['miss_sealed'], b['headers'], b['miss_ms'], b['ctor'],
            c['wall_ms'], c['miss'], c['miss_sealed'], c['headers'], c['miss_ms']))
