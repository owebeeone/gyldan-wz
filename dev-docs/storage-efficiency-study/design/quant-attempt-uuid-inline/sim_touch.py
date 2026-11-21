"""Which SEALED segment files does one same-instance update commit read, with and without the
attempt-UUID intern?  (Each Shared write transaction uses a fresh SegmentFiles context whose
first view() of a sealed segment runs a full-body software CRC-32C:
gyldan-mapped/include/gyldan/mapped/segment_files.h:432-470, 815-835.)

Read-only replay of the B+ reads over the stored state of generation g-1 of a closed DB.
Usage: sim_touch.py DBDIR FIRST_UPDATE_GEN [STEP]

Modelled reads (bplus_tree.h:229-250 image, 258-286 write, 300-375 insert_node, 377-398 path):
  insert into tree T with probe K: at every level the node descriptor, count slot + count Box,
  all 130 positions' directory paths (image + write), and the keys compared by binary search;
  find: per level descriptor, count slot + Box, compared keys + their slots, child slot.
  'before' = attempt intern (Forward find miss, Pool lower_bound+insert, Forward insert,
  Reverse insert) + 4 Index insert_or_assign (the 4 Index data slots changed in g) +
  2 Forward finds (instance, property: stand-ins are two load-era keys).
  'after'  = the same Index work + finds, evaluated on the post-load state (an after-world
  same-instance update never rewrites anything else), plus the segment of g-1's allocations.
"""
import bisect
import sys
from collections import Counter

sys.path.insert(0, r"E:\projects\limbo\gyldan-wz\dev-docs\storage-efficiency-study\design\quant-attempt-uuid-inline")
import attribute as A  # noqa: E402

POS = 130
W = 64
import os
TARGETS = os.environ.get("SIM_TARGETS") == "1"


class State:
    def __init__(self, db, gen):
        self.db = db
        self.gen = gen
        self.root = db.root(gen)
        self.touched = set()

    def seg(self, ref):
        if ref:
            self.touched.add(ref >> 48)

    def slot(self, s):
        ref, h = self.root["dir_node"], self.root["dir_height"]
        self.seg(ref)
        for lvl in range(h, 1, -1):
            if not ref:
                return 0
            ref = self.db.branch(ref)[(s >> (6 * (lvl - 1))) & 63]
            self.seg(ref)
        if not ref:
            return 0
        return self.db.leaf(ref).get(s & 63, 0)

    def word(self, ref, at):
        return self.db.word(ref, at)

    def node(self, ref):
        self.seg(ref)
        first = self.word(ref, 40 + 48)
        level = self.word(ref, 40 + 8)
        return first, level

    def count(self, first):
        box = self.slot(first)
        self.seg(box)
        return self.word(box, 48) if box else 0  # Box{size, value}: value at payload+40+8

    def key_bytes(self, ref):
        self.seg(ref)
        n = self.word(ref, 48)
        d = self.db.u.data(ref >> 48)
        off = (ref & A.MASK) + 56
        return bytes(d[off:off + n])

    def order(self, probe, keyref, fixed):
        kb = self.key_bytes(keyref)
        if fixed:
            k = int.from_bytes(kb, "little")
            return (probe > k) - (probe < k)
        return (probe > kb) - (probe < kb)

    def descend(self, top, height, probe, fixed, insert):
        ref, level = top, height - 1
        while True:
            first, lvl = self.node(ref)
            c = self.count(first)
            if insert:
                for p in range(POS):
                    v = self.slot(first + p)
                    if TARGETS:
                        self.seg(v)  # checked loads may validate each referenced target
            if lvl == 0:
                lo, hi = 0, c
                while lo < hi:
                    m = (lo + hi) // 2
                    o = self.order(probe, self.slot(first + 2 + m), fixed)
                    if o > 0:
                        lo = m + 1
                    else:
                        hi = m
                if lo < c:
                    self.seg(self.slot(first + 2 + W + lo))
                return
            lo, hi = 0, c - 1  # fences
            while lo < hi:
                m = (lo + hi) // 2
                o = self.order(probe, self.slot(first + 2 + m), fixed)
                if o >= 0:
                    lo = m + 1
                else:
                    hi = m
            ref = self.slot(first + 2 + W + lo)
            level -= 1

    def tree(self, name):
        top, height, _ = self.root[name]
        return top, height


def index_probes(db, g):
    """Key bytes of the Index rows whose data slot changed in g."""
    r0, r1 = db.root(g - 1), db.root(g)
    out = []
    for s in db.diff(r0["dir_node"], r0["dir_height"], r1["dir_node"], r1["dir_height"]):
        if db.owner(s) != 1:
            continue
        i = bisect.bisect_right(db.firsts, s) - 1
        first = db.nodes[i][0]
        pos = s - first
        if pos >= 2 + W:
            keyref = A.slot_value(db, r1, first + 2 + (pos - 2 - W))
            st = State(db, g)
            out.append(st.key_bytes(keyref))
    return out


def attempt_key(db, g):
    for a in db.by_gen[g]:
        if a["type"] == "bytes:bptbytes":
            st = State(db, g)
            return st.key_bytes(a["ref"])
    return None


def sealed_before(db, g):
    """Segments whose last allocation precedes the mark at g-1 (i.e. sealed for txn g)."""
    desc = {d["number"]: d for d in db.chain}
    return desc[g - 1]["mark_segment"]


def main():
    dbdir, first_update = sys.argv[1], int(sys.argv[2])
    step = int(sys.argv[3]) if len(sys.argv) > 3 else 250
    db = A.Db(dbdir)
    load_gen = first_update - 1
    loadkeys = [State(db, load_gen).key_bytes(a["ref"]) for a in db.by_gen[load_gen]
                if a["type"] == "bytes:bptbytes"]
    prop = None
    for g in range(1, load_gen + 1):
        for a in db.by_gen[g]:
            if a["type"] == "bytes:bptbytes":
                kb = State(db, g).key_bytes(a["ref"])
                if kb.endswith(b"p0"):
                    prop = kb
    finds = loadkeys[:1] + ([prop] if prop else loadkeys[1:2])
    top = db.top["number"]
    print(f"gen  open_seg  sealed  before_sealed_touched  intern_only  index+finds(before)  after")
    rows = []
    for g in list(range(first_update, top + 1, step)) + [top]:
        if g - 1 not in db.engstate:
            continue
        cur = sealed_before(db, g)  # segment holding the mark: open, not CRC-admitted
        K = attempt_key(db, g)
        nid = db.root(g - 1)["next_intern"]
        probes = index_probes(db, g)
        # intern work only
        si = State(db, g - 1)
        top_f, h_f = si.tree("forward")
        si.descend(top_f, h_f, K, False, False)
        top_p, h_p = si.tree("pool")
        si.descend(top_p, h_p, K, False, True)
        si.descend(top_f, h_f, K, False, True)
        top_r, h_r = si.tree("reverse")
        si.descend(top_r, h_r, nid, True, True)
        # index + finds on the real (before) state
        sx = State(db, g - 1)
        for p in probes:
            t, h = sx.tree("index")
            sx.descend(t, h, p, False, True)
        for f in finds:
            t, h = sx.tree("forward")
            sx.descend(t, h, f, False, False)
        # after world: index + finds on the post-load state, + segment of g-1's allocations
        sa = State(db, load_gen)
        for p in probes:
            t, h = sa.tree("index")
            sa.descend(t, h, p, False, True)
        for f in finds:
            t, h = sa.tree("forward")
            sa.descend(t, h, f, False, False)
        prev_seg = db.allocs[db.engstate[g - 1]]["ref"] >> 48
        after = (sa.touched | {prev_seg})
        sealed = lambda s: {x for x in s if 0 < x < cur}
        b = sealed(si.touched | sx.touched)
        row = {"gen": g, "open_segment": cur, "sealed_segments": cur - 1,
               "before_sealed_touched": len(b), "intern_only": len(sealed(si.touched)),
               "index_finds_before": len(sealed(sx.touched)), "after_sealed_touched": len(sealed(after)),
               "after_set": sorted(sealed(after))}
        rows.append(row)
        print(f"{g:5d} {cur:6d} {cur - 1:7d} {len(b):12d} {row['intern_only']:16d} "
              f"{row['index_finds_before']:16d} {row['after_sealed_touched']:10d} {row['after_set']}")
    import json
    with open(("sim_touch_targets_" if TARGETS else "sim_touch_") + dbdir.rstrip("/\\").split("/")[-1].split("\\")[-1] + ".json", "w") as f:
        json.dump(rows, f, indent=0)


if __name__ == "__main__":
    main()
