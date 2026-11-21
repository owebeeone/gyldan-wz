"""Causal split of B+ directory leaf copies per commit: which copies would vanish if the
intern trees (pool=2, intern_fwd=3, intern_rev=4) were not modified (read-only).

Usage: causal_leaves.py EMPIRICAL_DIR DBDIR SINCE_GEN [UNTIL_GEN]
For every directory radix leaf copied in a generation, diff its 64 entries against the previous
version of the same SlotId prefix (or treat all present entries as changed for a fresh leaf).
A leaf is 'kept' if any changed slot belongs to an index (tree 1) node, else 'intern-only'.
Also counts directory branch copies, object-table radix copies, and per-type bytes.
"""
import sys
from collections import defaultdict, Counter

sys.path.insert(0, sys.argv[1])
import layout  # noqa: E402

be = layout.be
POS = 130


def main():
    dbdir, since = sys.argv[2], int(sys.argv[3])
    until = int(sys.argv[4]) if len(sys.argv) > 4 else 1 << 62
    (u,) = layout.units(dbdir)
    top = u.chain()[0]
    allocs = []
    for seg in sorted(u.segments):
        end = top["mark_offset"] if seg == top["mark_segment"] else None
        allocs.extend(a for a in u.allocations(seg, end=end) if not a.get("anomaly"))
    nodes = []
    for a in allocs:
        if a["type"] == "tabobj:bptnode":
            d = u.data(a["segment"])
            t = a["payload"] + 40
            nodes.append((be(d, t + 48), be(d, t + 40)))  # first, owner
    nodes.sort()

    def owner_of(slot):
        for first, owner in nodes:
            if first <= slot < first + POS:
                return owner
        return None

    gens = defaultdict(list)
    types = defaultdict(Counter)
    for a in allocs:
        g = a["generation"]
        types[g][a["type"]] += a["size"] + 64 + a["padding"]
        if a["type"] == "tabobj:radix" and a["radix"] and a["radix"][2] == 8:
            gens[g].append(a)
    last_leaf = {}
    stat = Counter()
    ng = 0
    per_commit = []
    for g in sorted(gens):
        rs = gens[g]
        count = since <= g <= until
        words = {(a["segment"] << 48) | a["payload"]: a for a in rs}
        child_of = {}
        for w, a in words.items():
            if a["radix"][0] == "branch":
                d = u.data(a["segment"])
                node = a["payload"] + 40
                for i in range(64):
                    c = be(d, node + 32 + 8 * i)
                    if c in words:
                        child_of[c] = (w, i)
        prefix = {}

        def pfx(w):
            if w in prefix:
                return prefix[w]
            if w not in child_of:
                prefix[w] = 0
            else:
                parent, i = child_of[w]
                plevel = words[parent]["radix"][1]
                prefix[w] = pfx(parent) + i * (64 ** (plevel - 1))
            return prefix[w]

        kept = intern_only = fresh_intern = fresh_index = branches = 0
        kept_anc = set()
        for w, a in words.items():
            if a["radix"][0] != "leaf":
                branches += 1
                continue
            lo = pfx(w)
            d = u.data(a["segment"])
            node = a["payload"] + 40
            bm = be(d, node + 32)
            ents = [be(d, node + 40 + 8 * i) if bm >> i & 1 else None for i in range(64)]
            prev = last_leaf.get(lo)
            changed = [i for i in range(64) if (prev is None and ents[i] is not None)
                       or (prev is not None and ents[i] != prev[i])]
            last_leaf[lo] = ents
            owners = {owner_of(lo + i) for i in changed}
            if 1 in owners:
                kept += 1
                x = w
                while x in child_of:
                    x = child_of[x][0]
                    kept_anc.add(x)
                if prev is None:
                    fresh_index += 1
            else:
                intern_only += 1
                if prev is None:
                    fresh_intern += 1
        if not count:
            continue
        ng += 1
        stat["kept"] += kept
        stat["intern_only"] += intern_only
        stat["fresh_intern"] += fresh_intern
        stat["fresh_index"] += fresh_index
        stat["branches"] += branches
        stat["kept_branches"] += len(kept_anc)
        stat["objtable_radix"] += sum(1 for _ in [0]) * 0
        per_commit.append((g, kept, intern_only, branches))
    tb = Counter()
    for g, c in types.items():
        if since <= g <= until:
            tb.update(c)
    print(f"generations {ng} in [{since},{min(until, max(gens))}]")
    for k in ("kept", "intern_only", "fresh_intern", "fresh_index", "branches", "kept_branches"):
        print(f"  {k:14s} per commit {stat[k] / ng:6.2f}")
    print("  bytes/commit by type:", {k: round(v / ng) for k, v in sorted(tb.items(), key=lambda kv: -kv[1])})
    print("  total bytes/commit:", round(sum(tb.values()) / ng))
    print("  branches/commit histogram:", Counter(p[3] for p in per_commit).most_common(6))
    print("  kept-leaves/commit histogram:", Counter(p[1] for p in per_commit).most_common(6))


if __name__ == "__main__":
    main()
