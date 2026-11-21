"""Attribute every per-commit segment byte to the B+ tree (Index / Pool / InternForward /
InternReverse) that caused it, by diffing the slot directory between consecutive generations.

Read-only over a closed Shared database directory. Usage:
    attribute.py DBDIR FIRST_GEN [LAST_GEN] [--json OUT]

Method (exact for the stored bytes, no model):
  * Every generation g writes exactly one Root copy (tabobj:engstate). Root.directory holds the
    slot-directory RadixMap root (ref, height); Root.{index,pool,interns,intern_values} the tree
    roots (gyldan-engine/include/gyldan/engine/storage.h:98-108).
  * Every B+ node (tabobj:bptnode) records owner TreeId and first SlotId and owns the 130 slots
    [first, first+130) (gyldan-bplus-tree/include/gyldan/bplus_tree/nodes.h, bplus_tree.h:158-171,
    258-271). TreeIds: index 1, pool 2, forward 3, reverse 4 (storage.h:170-173).
  * Radix nodes created in generation g are mutated in place for the rest of g and copied at most
    once (gyldan-radix-map/include/gyldan/radix_map/radix_map.h:622-631), so the directory bytes of
    g are exactly the distinct leaves holding a changed slot plus their branch ancestors.
  * 'after' = the same diff restricted to slots owned by the Index tree (TreeId 1), i.e. the
    publication row and all other Index writes stay identical, the three intern inserts vanish.
"""
import json
import os
import sys
from collections import Counter, defaultdict

sys.path.insert(0, r"E:\projects\limbo\gyldan-wz\dev-docs\storage-efficiency-study\empirical")
import layout  # noqa: E402

be = layout.be
MASK = layout.OFFSET_MASK
LEAF_KIND = 0x677972786C656166
BRANCH_KIND = 0x6779727862726368
POSITIONS = 130
TREES = {1: "index", 2: "pool", 3: "forward", 4: "reverse"}


def align8(n):
    return (n + 7) & ~7


class Db:
    def __init__(self, dbdir):
        (self.u,) = layout.units(dbdir)
        self.chain = self.u.chain()
        top = self.chain[0]
        self.top = top
        self.allocs = {}            # ref -> alloc dict
        self.by_gen = defaultdict(list)
        self.engstate = {}
        self.nodes = []             # (first, owner, level, generation, ref)
        for seg in sorted(self.u.segments):
            if seg > top["mark_segment"]:
                break
            end = top["mark_offset"] if seg == top["mark_segment"] else None
            for a in self.u.allocations(seg, end=end):
                if a.get("anomaly"):
                    continue
                ref = (seg << 48) | a["payload"]
                a["ref"] = ref
                self.allocs[ref] = a
                self.by_gen[a["generation"]].append(a)
                if a["type"] == "tabobj:engstate":
                    if a["generation"] in self.engstate:
                        raise SystemExit(f"two engstate in generation {a['generation']}")
                    self.engstate[a["generation"]] = ref
                elif a["type"] == "tabobj:bptnode":
                    d = self.u.data(seg)
                    n = a["payload"] + 40
                    owner, first, level = be(d, n + 40), be(d, n + 48), be(d, n + 8)
                    self.nodes.append((first, owner, level, a["generation"], ref))
        self.nodes.sort()
        self.nodes_by_gen = defaultdict(list)
        for n in self.nodes:
            self.nodes_by_gen[n[3]].append(n)
        self.firsts = [n[0] for n in self.nodes]
        self._leaf_cache = {}
        self._branch_cache = {}

    def word(self, ref, at):
        return be(self.u.data(ref >> 48), (ref & MASK) + at)

    def root(self, gen):
        ref = self.engstate[gen]
        w = [self.word(ref, 40 + 8 * i) for i in range(19)]
        return {"dir_node": w[0], "dir_height": w[1], "dir_next": w[2],
                "index": (w[4], w[5], w[6]), "pool": (w[9], w[10], w[11]),
                "forward": (w[12], w[13], w[14]), "reverse": (w[15], w[16], w[17]),
                "next_intern": w[18]}

    def owner(self, slot):
        import bisect
        i = bisect.bisect_right(self.firsts, slot) - 1
        if i < 0:
            return None
        first, owner, *_ = self.nodes[i]
        return owner if slot < first + POSITIONS else None

    # radix nodes live inside a 40 B object-table envelope
    def leaf(self, ref):
        if ref == 0:
            return {}
        c = self._leaf_cache.get(ref)
        if c is None:
            assert self.word(ref, 40) == LEAF_KIND, hex(ref)
            bits = self.word(ref, 72)
            c = {i: self.word(ref, 80 + 8 * i) for i in range(64) if bits >> i & 1}
            self._leaf_cache[ref] = c
        return c

    def branch(self, ref):
        if ref == 0:
            return [0] * 64
        c = self._branch_cache.get(ref)
        if c is None:
            assert self.word(ref, 40) == BRANCH_KIND, hex(ref)
            c = [self.word(ref, 72 + 8 * i) for i in range(64)]
            self._branch_cache[ref] = c
        return c

    def created(self, ref):
        return self.word(ref, 40 + 24)

    def diff(self, a, ha, b, hb):
        """Changed slot ids between directory roots (a,ha) and (b,hb); heights may differ."""
        out = []

        def children(node, level):
            ref, real = node
            if not ref:
                return [(0, level - 1)] * 64
            if real == level:
                return [(c, level - 1) for c in self.branch(ref)]
            return [node] + [(0, level - 1)] * 63  # lower root = child 0 of a virtual node

        def rec(na, nb, level, prefix):
            if na == nb:
                return
            if level == 1:
                ea = self.leaf(na[0]) if na[0] else {}
                eb = self.leaf(nb[0]) if nb[0] else {}
                for i in set(ea) | set(eb):
                    if ea.get(i, 0) != eb.get(i, 0):
                        out.append(prefix * 64 + i)
                return
            ca, cb = children(na, level), children(nb, level)
            for i in range(64):
                if ca[i] == cb[i] or (not ca[i][0] and not cb[i][0]):
                    continue
                rec(ca[i], cb[i], level - 1, prefix * 64 + i)

        rec((a, ha), (b, hb), max(ha, hb), 0)
        return out

    def copied_nodes(self, gen):
        """Radix nodes of the directory created in gen, reachable from gen's root."""
        r = self.root(gen)
        leaves = branches = 0
        stack = [(r["dir_node"], r["dir_height"])]
        while stack:
            ref, lvl = stack.pop()
            if not ref or self.created(ref) != gen:
                continue
            if lvl == 1:
                leaves += 1
            else:
                branches += 1
                stack.extend((c, lvl - 1) for c in self.branch(ref) if c)
        return leaves, branches


def footprint(a):
    return 64 + a["size"] + a["padding"]


def analyse(dbdir, first, last=None, after_height=None):
    db = Db(dbdir)
    last = last or db.top["number"]
    gens = [g for g in range(first, last + 1) if g in db.engstate and g - 1 in db.engstate]
    rows = []
    base_root = db.root(first - 1)
    h_after = after_height or base_root["dir_height"]
    for g in gens:
        r0, r1 = db.root(g - 1), db.root(g)
        changed = db.diff(r0["dir_node"], r0["dir_height"], r1["dir_node"], r1["dir_height"])
        own = Counter()
        leaves_all, leaves_idx = set(), set()
        for s in changed:
            o = db.owner(s)
            own[TREES.get(o, str(o))] += 1
            leaves_all.add(s >> 6)
            if o == 1:
                leaves_idx.add(s >> 6)

        def branches(leafset, height):
            n = 0
            for lvl in range(2, height + 1):
                n += len({x >> (6 * (lvl - 1)) for x in leafset})
            return n

        lc, bc = db.copied_nodes(g)
        allocs = db.by_gen[g]
        radix_dir = [a for a in allocs if a["type"] == "tabobj:radix"]
        # classify non-directory allocations
        by_type = Counter()
        bytes_type = Counter()
        for a in allocs:
            by_type[a["type"]] += 1
            bytes_type[a["type"]] += footprint(a)
        # Box / key ownership: new slot values that point to allocations of this generation
        leaf1 = {}
        intern_refs, index_refs = set(), set()
        for s in changed:
            # value of slot s in generation g
            v = slot_value(db, r1, s)
            if v and v in db.allocs and db.allocs[v]["generation"] == g                     and db.allocs[v]["type"] != "tabobj:bptnode":  # nodes counted below
                (index_refs if db.owner(s) == 1 else intern_refs).add(v)
        intern_alloc_bytes = sum(footprint(db.allocs[v]) for v in intern_refs)
        intern_alloc_types = Counter(db.allocs[v]["type"] for v in intern_refs)
        index_alloc_bytes = sum(footprint(db.allocs[v]) for v in index_refs)
        nodes_g = db.nodes_by_gen.get(g, [])
        node_bytes = Counter()
        for n in nodes_g:
            node_bytes[TREES.get(n[1], str(n[1]))] += footprint(db.allocs[n[4]])
        referenced = intern_refs | index_refs | {n[4] for n in nodes_g}
        unref = [a for a in allocs if a["ref"] not in referenced and a["type"] in
                 ("tabobj:bptfield", "bytes:bptbytes", "bytes:fixedkey")]
        total = sum(footprint(a) for a in allocs)
        dir_bytes = sum(footprint(a) for a in radix_dir)
        rows.append({
            "gen": g, "total": total, "changed_slots": len(changed), "slot_owner": dict(own),
            "dir_leaves_census": sum(1 for a in radix_dir if a["size"] == 592),
            "dir_branches_census": sum(1 for a in radix_dir if a["size"] == 584),
            "dir_bytes_census": dir_bytes,
            "leaves_reach": lc, "branches_reach": bc,
            "leaves_diff": len(leaves_all), "branches_diff": branches(leaves_all, r1["dir_height"]),
            "leaves_after": len(leaves_idx), "branches_after": branches(leaves_idx, h_after),
            "height": r1["dir_height"], "dir_next": r1["dir_next"],
            "intern_alloc_bytes": intern_alloc_bytes, "intern_alloc_types": dict(intern_alloc_types),
            "index_alloc_bytes": index_alloc_bytes,
            "node_bytes": dict(node_bytes),
            "unreferenced": [(a["type"], footprint(a)) for a in unref],
            "counts": {k: r1[k][2] for k in ("index", "pool", "forward", "reverse")},
            "tree_heights": {k: r1[k][1] for k in ("index", "pool", "forward", "reverse")},
            "next_intern": r1["next_intern"],
            "pub_blob": pub_blob(db, allocs),
        })
    return db, rows, h_after


def slot_value(db, root, s):
    ref, h = root["dir_node"], root["dir_height"]
    for lvl in range(h, 1, -1):
        if not ref:
            return 0
        ref = db.branch(ref)[(s >> (6 * (lvl - 1))) & 63]
    if not ref:
        return 0
    return db.leaf(ref).get(s & 63, 0)


def pub_blob(db, allocs):
    """Footprint of the publication row blob and its after-footprint (InternId 8 B -> UUID 16 B)."""
    for a in allocs:
        if not a["type"].startswith("bytes:"):
            continue
        ref = a["ref"]
        n = db.word(ref, 40)
        if a["size"] != 40 + 8 + n or n < 16:
            continue
        prior = db.word(ref, 56)
        gen = a["generation"]
        expect = db.root(gen)["next_intern"] - 1 if gen in db.engstate else None
        if prior == n - 16 and db.word(ref, 48) == expect:
            # [InternId][prior length][prior]; the blob is the only one with this shape
            before = 64 + align8(a["size"])
            after_inline = 64 + align8(a["size"] + 8)
            after_tagged = 64 + align8(a["size"] + 16)
            return {"content": n, "prior": prior, "intern_id": db.word(ref, 48),
                    "before": before, "after_uuid": after_inline, "after_tag_uuid": after_tagged}
    return None


def summarize(rows, h_after):
    n = len(rows)
    keys = ["total", "dir_bytes_census", "dir_leaves_census", "dir_branches_census", "leaves_reach",
            "branches_reach", "leaves_diff", "branches_diff", "leaves_after", "branches_after",
            "intern_alloc_bytes", "index_alloc_bytes", "changed_slots"]
    s = {k: sum(r[k] for r in rows) / n for k in keys}
    own = Counter()
    for r in rows:
        own.update(r["slot_owner"])
    s["slot_owner_per_commit"] = {k: v / n for k, v in own.items()}
    nb = Counter()
    for r in rows:
        nb.update(r["node_bytes"])
    s["bptnode_bytes_per_commit"] = {k: v / n for k, v in nb.items()}
    it = Counter()
    for r in rows:
        it.update(r["intern_alloc_types"])
    s["intern_alloc_types_per_commit"] = {k: v / n for k, v in it.items()}
    s["unreferenced_per_commit"] = sum(len(r["unreferenced"]) for r in rows) / n
    s["unreferenced_bytes_per_commit"] = sum(b for r in rows for _, b in r["unreferenced"]) / n
    pb = [r["pub_blob"] for r in rows if r["pub_blob"]]
    s["pub_blob_found"] = len(pb)
    if pb:
        s["pub_blob_delta_uuid"] = sum(p["after_uuid"] - p["before"] for p in pb) / len(pb)
        s["pub_blob_delta_tag_uuid"] = sum(p["after_tag_uuid"] - p["before"] for p in pb) / len(pb)
    # bytes the change removes
    dir_before = s["leaves_diff"] * 656 + s["branches_diff"] * 648
    dir_after = s["leaves_after"] * 656 + s["branches_after"] * 648
    intern_nodes = sum(v for k, v in s["bptnode_bytes_per_commit"].items() if k != "index")
    removed = (dir_before - dir_after) + s["intern_alloc_bytes"] + intern_nodes \
        + s["unreferenced_bytes_per_commit"]
    s["dir_model_before"] = dir_before
    s["dir_model_after"] = dir_after
    s["intern_node_bytes"] = intern_nodes
    s["removed_per_commit"] = removed
    s["after_uuid"] = s["total"] - removed + s.get("pub_blob_delta_uuid", 8)
    s["after_tag_uuid"] = s["total"] - removed + s.get("pub_blob_delta_tag_uuid", 16)
    s["h_after"] = h_after
    return s


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    out = None
    if "--json" in sys.argv:
        out = sys.argv[sys.argv.index("--json") + 1]
        args = [a for a in args if a != out]
    dbdir, first = args[0], int(args[1])
    last = int(args[2]) if len(args) > 2 else None
    db, rows, h_after = analyse(dbdir, first, last)
    s = summarize(rows, h_after)
    print(json.dumps(s, indent=1))
    if out:
        with open(out, "w") as f:
            json.dump({"db": dbdir, "first": first, "summary": s, "rows": rows}, f, indent=0)


if __name__ == "__main__":
    main()
