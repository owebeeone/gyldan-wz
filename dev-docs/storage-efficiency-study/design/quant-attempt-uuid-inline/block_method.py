"""Second, independent attribution: the attempt intern is one contiguous run of allocations.

Layout::publication (gyldan-engine/include/gyldan/engine/model_layout.h:357-365) interns the
attempt UUID and then puts the publication row, so in every generation the allocations from the
LAST Pool key ('bptbytes' payload of 17 bytes, 0x01+UUID) up to (excluding) the publication row
blob are exactly the attempt intern's: Pool key, value/count Boxes, Reverse fixed key, B+ node
splits, and the directory radix nodes FIRST copied by it.  Radix nodes copied earlier in the same
generation are mutated in place (radix_map.h:622-631), so they are not in the run.

A radix node in the run is still needed without the intern iff some slot below it that changed
in this generation is owned by a non-intern tree (the Index); later Index puts would then copy it.
Usage: block_method.py DBDIR FIRST_GEN [LAST_GEN]
"""
import json
import sys
from collections import Counter

sys.path.insert(0, r"E:\projects\limbo\gyldan-wz\dev-docs\storage-efficiency-study\design\quant-attempt-uuid-inline")
import attribute as A  # noqa: E402


def copied_with_prefix(db, gen):
    """{node_ref: (level, prefix)} for directory nodes created in gen and reachable from its root."""
    r = db.root(gen)
    out = {}
    stack = [(r["dir_node"], r["dir_height"], 0)]
    while stack:
        ref, lvl, prefix = stack.pop()
        if not ref or db.created(ref) != gen:
            continue
        out[ref] = (lvl, prefix)
        if lvl > 1:
            for i, c in enumerate(db.branch(ref)):
                if c:
                    stack.append((c, lvl - 1, prefix * 64 + i))
    return out


def main():
    dbdir, first = sys.argv[1], int(sys.argv[2])
    db = A.Db(dbdir)
    last = int(sys.argv[3]) if len(sys.argv) > 3 else db.top["number"]
    tot = Counter()
    n = 0
    for g in range(first, last + 1):
        if g not in db.engstate or g - 1 not in db.engstate:
            continue
        allocs = sorted(db.by_gen[g], key=lambda a: a["ref"])
        pb = A.pub_blob(db, allocs)
        pub = None
        for a in allocs:
            if a["type"].startswith("bytes:") and pb and db.word(a["ref"], 40) == pb["content"] \
                    and db.word(a["ref"], 56) == pb["prior"]:
                pub = a["ref"]
        keys = [a for a in allocs if a["type"] == "bytes:bptbytes" and a["ref"] < pub
                and db.word(a["ref"], 48) == 17 and (db.word(a["ref"], 56) >> 56) == 1]
        if not keys or pub is None:
            continue
        start = keys[-1]["ref"]
        block = [a for a in allocs if start <= a["ref"] < pub]
        r0, r1 = db.root(g - 1), db.root(g)
        changed = db.diff(r0["dir_node"], r0["dir_height"], r1["dir_node"], r1["dir_height"])
        idx_leaves = {s >> 6 for s in changed if db.owner(s) not in (2, 3, 4)}
        nodes = copied_with_prefix(db, g)
        saved = Counter()
        kept_radix = 0
        for a in block:
            fp = A.footprint(a)
            if a["type"] == "tabobj:radix":
                lvl, prefix = nodes.get(a["ref"], (None, None))
                if lvl is None:
                    saved["radix_unreachable"] += fp
                    continue
                needed = any((leaf >> (6 * (lvl - 1))) == prefix for leaf in idx_leaves)
                if needed:
                    kept_radix += fp
                else:
                    saved["radix_leaf" if lvl == 1 else "radix_branch"] += fp
            else:
                saved[a["type"]] += fp
        tot.update(saved)
        tot["kept_radix_in_block"] += kept_radix
        tot["block_bytes"] += sum(A.footprint(a) for a in block)
        tot["total"] += sum(A.footprint(a) for a in allocs)
        tot["pub_delta"] += pb["after_uuid"] - pb["before"]
        n += 1
    res = {k: v / n for k, v in tot.items()}
    res["generations"] = n
    res["saved_per_commit"] = sum(v for k, v in res.items()
                                  if k not in ("kept_radix_in_block", "block_bytes", "total",
                                               "pub_delta", "generations"))
    res["after_per_commit"] = res["total"] - res["saved_per_commit"] + res["pub_delta"]
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
