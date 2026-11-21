import json, sys
KEYS = ['wall_ms','find','hit','miss','miss_sealed','miss_found','miss_null','early_null','headers','reparsed','scan_stores','restores','scan_kib','skipped_kib','miss_ms','ctor','ctor_ms','lowered']
for p in sys.argv[1:]:
    for line in open(p, encoding='utf-8'):
        line = line.strip()
        if not line.startswith('{'):
            continue
        d = json.loads(line)
        print('==', p, d['variant'], d['mode'], d['n'], d['commits'], 'files', d['files'], 'bytes', d['bytes'])
        for k in ['load_per_batch','begin','set','commit','total','create_per_instance','commit_per_instance']:
            if k in d:
                v = d[k]
                print('  %-20s' % k, ' '.join('%s=%s' % (x, round(v[x], 4)) for x in KEYS if v.get(x)))
