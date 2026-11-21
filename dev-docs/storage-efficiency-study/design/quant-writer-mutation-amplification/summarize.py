import json, sys, collections
rows=[json.loads(l) for l in open(sys.argv[1] if len(sys.argv)>1 else 'results/runs.jsonl',encoding='utf-8') if '"r":}' not in l]
g=collections.defaultdict(list)
for r in rows: g[(r['args'],r['variant'])].append(r['r'])
def keyorder(a):
    m,n=a.split()[:2]; return (m,int(n))
for args in sorted({r['args'] for r in rows}, key=keyorder):
    b=g[(args,'ov_base')]; p=g[(args,'ov_patch')]
    if not b or not p: continue
    same = all(x['alloc_seq_hash']==b[0]['alloc_seq_hash'] and x['content_hash']==b[0]['content_hash'] for x in b+p)
    if b[0]['mode']=='update':
        f=lambda L,k: sum(x[k] for x in L)/len(L)
        fc=lambda L,k: sum(x['per_commit'][k] for x in L)/len(L)
        print(f"{args:18s} identical={same} total_ms {f(b,'total_ms'):.3f}->{f(p,'total_ms'):.3f} ({f(b,'total_ms')/f(p,'total_ms'):.2f}x) "
              f"median {f(b,'total_ms_median'):.3f}->{f(p,'total_ms_median'):.3f} commit {f(b,'commit_ms'):.3f}->{f(p,'commit_ms'):.3f} set {f(b,'set_ms'):.3f}->{f(p,'set_ms'):.3f} "
              f"bpt {fc(b,'bpt_ms'):.3f}->{fc(p,'bpt_ms'):.3f} ({fc(b,'bpt_ms')/max(fc(p,'bpt_ms'),1e-9):.2f}x) dir_find {fc(b,'dir_find'):.0f}->{fc(p,'dir_find'):.0f} "
              f"dir_open {fc(b,'dir_open'):.0f}->{fc(p,'dir_open'):.0f} mutget {fc(b,'mut_get_dir'):.0f}->{fc(p,'mut_get_dir'):.0f} ctxget {fc(b,'ctx_get'):.0f} "
              f"mirror {fc(b,'dir_mirror_load'):.0f}->{fc(p,'dir_mirror_load'):.0f} copyops {fc(b,'dir_copy_field_ops'):.0f}->{fc(p,'dir_copy_field_ops'):.0f} "
              f"allocs {fc(b,'allocs'):.2f}/{fc(p,'allocs'):.2f} bytes {fc(b,'alloc_bytes'):.0f}/{fc(p,'alloc_bytes'):.0f} load_ms/inst {f(b,'load_ms_per_instance'):.2f}->{f(p,'load_ms_per_instance'):.2f}")
    else:
        f=lambda L,k: sum(x[k] for x in L)/len(L)
        fc=lambda L,s,k: sum(x[s][k] for x in L)/len(L)
        print(f"{args:18s} identical={same} total/inst {f(b,'total_ms_per_instance'):.3f}->{f(p,'total_ms_per_instance'):.3f} ({f(b,'total_ms_per_instance')/f(p,'total_ms_per_instance'):.2f}x) "
              f"create {f(b,'create_ms_per_instance'):.3f}->{f(p,'create_ms_per_instance'):.3f} commit {f(b,'commit_ms_per_instance'):.3f}->{f(p,'commit_ms_per_instance'):.3f} "
              f"bpt(commit) {fc(b,'commit_per_instance','bpt_ms'):.3f}->{fc(p,'commit_per_instance','bpt_ms'):.3f} dir_find {fc(b,'commit_per_instance','dir_find'):.0f}->{fc(p,'commit_per_instance','dir_find'):.0f} "
              f"mutget {fc(b,'commit_per_instance','mut_get_dir'):.0f}->{fc(p,'commit_per_instance','mut_get_dir'):.0f} pend {fc(b,'commit_per_instance','mut_get_pending'):.0f}->{fc(p,'commit_per_instance','mut_get_pending'):.0f} "
              f"mirror {fc(b,'commit_per_instance','dir_mirror_load'):.0f}->{fc(p,'commit_per_instance','dir_mirror_load'):.0f} "
              f"allocs/inst {fc(b,'commit_per_instance','allocs'):.2f} bytes/inst {fc(b,'commit_per_instance','alloc_bytes'):.0f}")
