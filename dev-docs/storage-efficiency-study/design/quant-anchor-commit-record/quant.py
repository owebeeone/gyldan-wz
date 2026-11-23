"""Quantify 'anchor-commit-record' from the stored allocation census (read-only, closed DBs).

For every generation g (with a Root copy in g and g-1) the allocations of g are split, by
allocation ADDRESS, into the phases of BasicDatabase::Session::commit (database.h:1057-1094),
because each transaction allocates with a bump pointer in program order:

  P0 begin    Writer ctor root_.write(tx_): Root envelope copy (tabobj:engstate) + object-table
              radix leaf path copy (untyped 'radix')            storage.h:406-411, table_store.h:490-530
  P1 apply    Txn::apply user rows (slot/instance/creation rows, new interns)   database.h:1082
  P2 attempt  Layout::publication -> intern_uuid(attempt): pool/forward/reverse inserts
                                                                 model_layout.h:357-358
  P3 meta     publication row + record_metadata rows (birth/base/creation/touched rows,
              descriptor row)                                    model_layout.h:359-364, unit_metadata.h:205-259
  P4 commit   Anchor (enganchr) + generation descriptor          storage.h:535-546

Cut points are found from the slot directory (exact, no size heuristics):
  B = header of the publication row Blob (Index key [7]); C = end of the descriptor row Box
  (Index key [8]); A = header of the pool bytes of the attempt InternId (the reverse-tree
  entry whose fixed key equals the publication row's first word).

Directory radix copies are copy-once per transaction (radix_map.h:622-631), so the directory
nodes allocated inside [A, C] are exactly those first needed by the intern/metadata steps and
disappear with them; nothing after C touches the directory.

Scenarios (bytes per generation, footprint = 64 B AllocationHeader + payload + alignment pad):
  S0 before   : measured
  S1 attempt-uuid-inline only: S0 - P2 + growth of the publication Blob by 8 B (InternId->UUID)
  S2 this candidate with inline attempt UUID in the record: P1 + AnchorV2 + record + gendesc
  S3 this candidate, attempt UUID still interned (record keeps the InternId): S2 + P2 - 8
  S2b as S2 but the record is inlined in the (variable-size) AnchorV2 (no 2nd header)
Usage: quant.py DBDIR [first_gen] [last_gen] [--json OUT]
"""
import bisect
import json
import os
import sys
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, r"E:\projects\limbo\gyldan-wz\dev-docs\storage-efficiency-study\empirical")
import attribute_base as ab  # noqa: E402  (copied unchanged from quant-attempt-uuid-inline)
import layout  # noqa: E402

be = layout.be
MASK = layout.OFFSET_MASK
HDR = 64
ANCHOR_V2_PAYLOAD = 152 + 24 + 8 + 8   # Root fields (19 words) + table state + previous + generation
RECORD_REF = 8                          # variant A: AnchorV2 holds a fixed ref to the record
CHUNK_LIMIT = 4 * 1024 * 1024 - 4096 - 64  # conservative largest_object for 4 MiB segments


def a8(n):
    return (n + 7) & ~7


def fp(a):
    return HDR + a["size"] + a["padding"]


def lin(a):
    return (a["segment"], a["payload"] - HDR)


def key_numbers(db, ref):
    """Decode the leading key_encoding number parts (0x80 + 8 B BE) of a bptbytes key."""
    a = db.allocs.get(ref)
    if not a or a["type"] != "bytes:bptbytes":
        return None, None
    d = db.u.data(ref >> 48)
    p = ref & MASK
    n = be(d, p + 48)
    raw = d[p + 56:p + 56 + n]
    out = []
    i = 0
    while i + 9 <= len(raw) and raw[i] == 0x80:
        out.append(int.from_bytes(raw[i + 1:i + 9], "big"))
        i += 9
    return tuple(out), raw


META_ENTRIES = {1: "birth", 2: "base", 3: "creation", 4: "touched"}


def row_kind(nums):
    if not nums:
        return "unknown"
    if nums[0] == 7:
        return "publication"
    if nums[0] == 8:
        if len(nums) == 1:
            return "descriptor"
        return "meta:" + META_ENTRIES.get(nums[1], f"registry{nums[1]}")
    return {1: "next_creation", 2: "instance", 3: "slot", 4: "creation_idx",
            5: "concept_creation", 6: "store_slot"}.get(nums[0], f"idx{nums[0]}")


class Census:
    def __init__(self, dbdir):
        self.db = ab.Db(dbdir)

    def node_of(self, slot):
        i = bisect.bisect_right(self.db.firsts, slot) - 1
        if i < 0:
            return None
        n = self.db.nodes[i]
        return n if slot < n[0] + ab.POSITIONS else None

    def index_row(self, root, slot, node):
        """(kind, key numbers) of the Index row owning a data/key slot."""
        first = node[0]
        off = slot - first
        if 2 <= off < 66:
            kslot = slot
        elif off >= 66:
            kslot = first + 2 + (off - 66)
        else:
            return "node:count" if off == 0 else "node:next", None
        kref = ab.slot_value(self.db, root, kslot)
        nums, _ = key_numbers(self.db, kref)
        return row_kind(nums), nums

    def box_held(self, ref):
        a = self.db.allocs.get(ref)
        if not a or a["type"] != "tabobj:bptfield":
            return None
        return self.db.word(ref, 48)

    def generation(self, g):
        db = self.db
        r0, r1 = db.root(g - 1), db.root(g)
        changed = db.diff(r0["dir_node"], r0["dir_height"], r1["dir_node"], r1["dir_height"])
        allocs = sorted(db.by_gen[g], key=lin)
        rows = Counter()
        tk_bytes = tk_rows = 0
        pub_box = desc_box = None
        reverse_data = []
        slot_class = {}   # slot -> 'intern' | 'meta' | 'user'
        for s in changed:
            node = self.node_of(s)
            if node is None:
                rows["orphan"] += 1
                continue
            owner = node[1]
            if owner == 1:
                kind, nums = self.index_row(r1, s, node)
                if kind == "unknown":  # erased row: look in r0
                    kind, nums = self.index_row(r0, s, node)
                rows[kind] += 1
                off = s - node[0]
                if off >= 66 and kind == "meta:touched":
                    held = self.box_held(ab.slot_value(db, r1, s))
                    if held in db.allocs and db.allocs[held]["generation"] == g:
                        tk_bytes += db.word(held, 40) - 16
                        tk_rows += 1
                if off >= 66 and kind in ("publication", "descriptor"):
                    v = ab.slot_value(db, r1, s)
                    if kind == "publication":
                        pub_box = v
                    else:
                        desc_box = v
            elif owner == 4 and s - node[0] >= 66:
                reverse_data.append((s, node))
            rows[f"tree{owner}"] += 1
            if owner != 1:
                slot_class[s] = "intern"
            elif kind in ("publication", "descriptor") or kind.startswith("meta:"):
                slot_class[s] = "meta"
            else:
                slot_class[s] = "user"
        if pub_box is None or desc_box is None:
            return None
        pub_blob = self.box_held(pub_box)
        desc_blob = self.box_held(desc_box)
        X = db.word(pub_blob, 48)               # attempt InternId (first word of the row)
        prior_len = db.word(pub_blob, 56)
        content = db.word(pub_blob, 40)
        assert content == 16 + prior_len, (g, content, prior_len)
        # descriptor counts (unit_metadata.h:209-230): 2 bytes + 12 words (+ version)
        dd = db.u.data(desc_blob >> 48)
        dp = (desc_blob & MASK) + 48
        dlen = db.word(desc_blob, 40)
        words = [int.from_bytes(dd[dp + 2 + 8 * i: dp + 10 + 8 * i], "big") for i in range(12)]
        # words: 0 database 1 unit 2 parent 3 label 4 change 5 next_child 6 birth# 7 base#
        #        8 creations# 9 touched# 10 children# 11 version
        birth_n, base_n, creations_n, touched_n, children_n = words[6], words[7], words[8], \
            words[9], words[10]
        # attempt intern start: reverse-tree entry whose fixed key holds X
        A = None
        for s, node in reverse_data:
            kslot = node[0] + 2 + (s - node[0] - 66)
            kref = ab.slot_value(db, r1, kslot)
            ka = db.allocs.get(kref)
            if not ka or ka["generation"] != g:
                continue
            kd = db.u.data(kref >> 48)
            kp = (kref & MASK) + 56          # 'fixedkey' tag, length, InternId (native LE)
            if int.from_bytes(kd[kp:kp + 8], "little") == X:
                held = self.box_held(ab.slot_value(db, r1, s))
                if held in db.allocs and db.allocs[held]["generation"] == g:
                    A = lin(db.allocs[held])
        B = lin(db.allocs[pub_blob])
        if A is None or A > B:
            A = B
        Cend = lin(db.allocs[desc_box])
        phase = Counter()
        ptypes = defaultdict(Counter)
        for a in allocs:
            t = a["type"]
            at = lin(a)
            if t in ("tabobj:engstate", "radix"):
                ph = "P0"
            elif t in ("enganchr", "gen_descriptor"):
                ph = "P4:" + t
            elif at < A:
                ph = "P1"
            elif at < B:
                ph = "P2"
            elif at <= Cend:
                ph = "P3"
            else:
                ph = "P4:other"
            phase[ph] += fp(a)
            ptypes[ph][t] += fp(a)
        total = sum(phase.values())
        # touched key lengths: today a touched cell is 16 B + encoded key; read the row blobs
        touched_keybytes = tk_bytes if tk_rows == touched_n else touched_n * 1
        # record payload (word-aligned header, packed lists)
        def record(id_bytes):
            hdr = 6 * 8
            body = id_bytes + a8(prior_len) + 16 * base_n + 8 * creations_n \
                + a8(touched_n * (16 + 1) + touched_keybytes)
            pay = hdr + body
            chunks = max(1, -(-pay // CHUNK_LIMIT))
            return a8(pay) + (chunks - 1) * (HDR + 8)
        rec_inline = record(16)
        rec_id = record(8)
        pub_fp = fp(db.allocs[pub_blob])
        pub_fp_uuid = HDR + a8(db.allocs[pub_blob]["size"] + 8)
        gd = phase["P4:gen_descriptor"]
        other4 = phase["P4:other"]
        anchor_v2 = HDR + ANCHOR_V2_PAYLOAD + RECORD_REF
        # exact directory model from slot sets (copy-once radix nodes; leaf 656 B, branch 648 B)
        h = r1["dir_height"]

        def dir_cost(slots):
            leaves = {x >> 6 for x in slots}
            br = sum(len({x >> (6 * lvl) for x in slots}) for lvl in range(2, h + 1))
            return 656 * len(leaves) + 648 * br, len(leaves), br
        dir_all, l_all, b_all = dir_cost(changed)
        census_dir = sum(fp(a) for a in allocs if a["type"] == "tabobj:radix")
        user = [x for x, c in slot_class.items() if c == "user"]
        user_meta = [x for x, c in slot_class.items() if c != "intern"]
        dir_s1, l_s1, b_s1 = dir_cost(user_meta)
        dir_s2, l_s2, b_s2 = dir_cost(user)
        nondir = {k: v - ptypes[k].get("tabobj:radix", 0) for k, v in phase.items()}
        s0 = total
        s1 = total - phase["P2"] + (pub_fp_uuid - pub_fp)
        # exact variants (valid when interns change only for the attempt UUID, i.e. update gens)
        s1x = total - census_dir - nondir.get("P2", 0) + dir_s1 + (pub_fp_uuid - pub_fp)
        s2x = nondir.get("P1", 0) + dir_s2 + anchor_v2 + (HDR + rec_inline) + gd + other4
        s2 = phase["P1"] + anchor_v2 + (HDR + rec_inline) + gd + other4
        s2b = phase["P1"] + HDR + ANCHOR_V2_PAYLOAD + 8 + rec_inline + gd + other4  # +8 length word
        s3 = phase["P1"] + phase["P2"] + anchor_v2 + (HDR + rec_id) + gd + other4
        return {"gen": g, "total": total, "phase": dict(phase),
                "phase_types": {k: dict(v) for k, v in ptypes.items()},
                "rows": dict(rows), "prior_len": prior_len, "desc_len": dlen,
                "counts": {"birth": birth_n, "base": base_n, "creations": creations_n,
                           "touched": touched_n, "children": children_n},
                "record_payload": rec_inline, "touched_rows_seen": tk_rows,
                "touched_key_bytes": touched_keybytes, "S0": s0, "S1": s1, "S2": s2, "S2b": s2b, "S3": s3,
                "S1x": s1x, "S2x": s2x, "dir_census": census_dir, "dir_model_all": dir_all,
                "dir_leaves": [l_all, l_s1, l_s2], "dir_branches": [b_all, b_s1, b_s2],
                "dir_P1": ptypes["P1"].get("tabobj:radix", 0), "dir_S2_model": dir_s2,
                "dir_height": r1["dir_height"], "dir_next": r1["dir_next"],
                "index_entries": r1["index"][2]}


def summarize(rows):
    n = len(rows)
    s = {"generations": n}
    for k in ("total", "S0", "S1", "S1x", "S2", "S2x", "S2b", "S3", "record_payload",
              "dir_census", "dir_model_all", "dir_P1", "dir_S2_model"):
        s[k] = sum(r[k] for r in rows) / n
    ph = Counter()
    pt = defaultdict(Counter)
    rc = Counter()
    for r in rows:
        ph.update(r["phase"])
        rc.update(r["rows"])
        for k, v in r["phase_types"].items():
            pt[k].update(v)
    s["phase"] = {k: v / n for k, v in sorted(ph.items())}
    s["phase_types"] = {k: {t: b / n for t, b in sorted(v.items(), key=lambda x: -x[1])}
                        for k, v in sorted(pt.items())}
    s["changed_slots_per_gen"] = {k: v / n for k, v in sorted(rc.items())}
    s["counts_mean"] = {k: sum(r["counts"][k] for r in rows) / n for k in rows[0]["counts"]}
    s["dir_leaves_mean[all,S1,S2]"] = [sum(r["dir_leaves"][i] for r in rows) / n for i in range(3)]
    s["dir_branches_mean[all,S1,S2]"] = [sum(r["dir_branches"][i] for r in rows) / n for i in range(3)]
    s["saving_S1x_to_S2x_incremental"] = s["S1x"] - s["S2x"]
    s["saving_S0_to_S2"] = s["S0"] - s["S2"]
    s["saving_S1_to_S2_incremental"] = s["S1"] - s["S2"]
    s["saving_S0_to_S3_standalone"] = s["S0"] - s["S3"]
    s["saving_S1_to_S2b_incremental"] = s["S1"] - s["S2b"]
    return s


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    out = None
    if "--json" in sys.argv:
        out = sys.argv[sys.argv.index("--json") + 1]
        args = [a for a in args if a != out]
    c = Census(args[0])
    top = c.db.top["number"]
    first = int(args[1]) if len(args) > 1 else 2
    last = int(args[2]) if len(args) > 2 else top
    rows, skipped = [], []
    for g in range(first, last + 1):
        if g not in c.db.engstate or g - 1 not in c.db.engstate:
            skipped.append(g)
            continue
        r = c.generation(g)
        if r is None:
            skipped.append(g)
            continue
        rows.append(r)
    s = summarize(rows)
    s["skipped"] = skipped[:20]
    print(json.dumps(s, indent=1))
    if out:
        with open(out, "w") as f:
            json.dump({"db": args[0], "summary": s, "rows": rows}, f, indent=0)


if __name__ == "__main__":
    main()
