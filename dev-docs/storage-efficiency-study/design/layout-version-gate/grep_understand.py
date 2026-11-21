import json, re, sys
d = json.load(open(sys.argv[1], encoding='utf-8'))
pat = re.compile(sys.argv[2], re.I)
for r in d['results']:
    key = r.get('key') or r.get('id') or r.get('subsystem')
    for k, v in r.items():
        s = json.dumps(v, ensure_ascii=False) if not isinstance(v, str) else v
        for m in pat.finditer(s):
            a = max(0, m.start()-300); b = min(len(s), m.end()+300)
            print(f"[{key}.{k}] ...{s[a:b]}...")
            print()
