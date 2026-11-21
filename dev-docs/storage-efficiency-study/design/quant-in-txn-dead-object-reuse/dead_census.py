"""Per-generation reachability census: which allocations created by transaction g are
unreachable from g's own GenerationDescriptor (i.e. belong to no revision).

Read-only over a closed database directory. Reuses the empirical decoder (layout.py).

Address encoding (verified from TableStore envelope encoded_self words, see probe_enc.py):
  stored ref word (big-endian) = (segment << 48) | payload_offset
Reachability is conservative: every aligned 8-byte word of a reachable allocation's payload that
equals (exactly, or interior with --interior) the address of an allocation created in the same
generation is followed. Older allocations are immutable (GEN-33) and cannot point at newer ones,
so the walk only needs generation-g allocations.

Usage: dead_census.py DBDIR [first_gen] [last_gen] [--interior] [--json OUT]
"""
import bisect
import json
import os
import struct
import sys
from collections import Counter, defaultdict

EMP = r"E:/projects/limbo/gyldan-wz/dev-docs/storage-efficiency-study/empirical"
sys.path.insert(0, EMP)
import layout  # noqa: E402

be = layout.be


def words(data, at, size):
    n = size // 8
    return struct.unpack_from(">%dQ" % n, data, at) if n else ()


def load(dbdir):
    (u,) = layout.units(dbdir)
    chain = u.chain()
    top = chain[0]
    allocs = []
    for seg in sorted(u.segments):
        if seg > top["mark_segment"]:
            break
        end = top["mark_offset"] if seg == top["mark_segment"] else None
        for a in u.allocations(seg, end=end):
            if a.get("anomaly"):
                continue
            a["addr"] = (seg << 48) | a["payload"]
            allocs.append(a)
    return u, chain, allocs


def classify(u, a, by_addr, allocs):
    d = u.data(a["segment"])
    p = a["payload"]
    t = a["type"]
    if t == "tabobj:bptfield":
        size_word = be(d, p + 40)
        val = be(d, p + 48)
        if val in by_addr:
            return "box:value->" + allocs[by_addr[val]]["type"], val
        return "box:int(size=%d)" % size_word, val
    if t.startswith("bytes:"):
        tag = t.split(":", 1)[1]
        if tag in ("bptbytes", "fixedkey"):
            return "bytes:" + tag, None
        # engine Blob: Word size + value bytes (storage.h:221-232)
        ln = be(d, p + 40)
        return "blob(len=%d)" % ln, ln
    return t, None


def analyse(dbdir, first_gen=None, last_gen=None, interior=False, keep_dead=False):
    u, chain, allocs = load(dbdir)
    by_addr = {a["addr"]: i for i, a in enumerate(allocs)}
    sorted_addrs = sorted(by_addr)
    by_gen = defaultdict(list)
    for i, a in enumerate(allocs):
        by_gen[a["generation"]].append(i)
    desc_of = {c["number"]: c for c in chain}
    marks = {r["generation"]: r["bytes"] for r in layout.per_generation(u, chain)}

    def target(w, g):
        i = by_addr.get(w)
        if i is not None:
            return i if allocs[i]["generation"] == g else None
        if not interior or (w >> 48) == 0:
            return None
        k = bisect.bisect_right(sorted_addrs, w) - 1
        if k < 0:
            return None
        i = by_addr[sorted_addrs[k]]
        a = allocs[i]
        if a["addr"] <= w < a["addr"] + a["size"] and a["generation"] == g:
            return i
        return None

    rows = []
    dead_all = {}
    for g in sorted(by_gen):
        if first_gen is not None and g < first_gen:
            continue
        if last_gen is not None and g > last_gen:
            continue
        desc = desc_of.get(g)
        members = by_gen[g]
        live = set()
        if desc is not None:
            root = by_addr.get(desc["address"])
            stack = [root] if root is not None else []
            if root is not None:
                live.add(root)
            while stack:
                i = stack.pop()
                a = allocs[i]
                for w in words(u.data(a["segment"]), a["payload"], a["size"]):
                    if w == 0:
                        continue
                    j = target(w, g)
                    if j is not None and j not in live:
                        live.add(j)
                        stack.append(j)
        dead = [i for i in members if i not in live]
        total_b = sum(allocs[i]["size"] + 64 + allocs[i]["padding"] for i in members)
        dc = Counter()
        db = Counter()
        ints = Counter()
        live_ints = Counter()
        for i in live:
            if allocs[i]["type"] == "tabobj:bptfield":
                cls, v = classify(u, allocs[i], by_addr, allocs)
                if cls.startswith("box:int"):
                    live_ints[v] += 1
        for i in dead:
            cls, v = classify(u, allocs[i], by_addr, allocs)
            if cls.startswith("box:int"):
                ints[v] += 1
            dc[cls] += 1
            db[cls] += allocs[i]["size"] + 64 + allocs[i]["padding"]
            dead_all[allocs[i]["addr"]] = i
        tc = Counter(allocs[i]["type"] for i in members)
        rows.append({"generation": g, "has_descriptor": desc is not None,
                     "allocs": len(members), "alloc_bytes": total_b,
                     "mark_bytes": marks.get(g), "live": len(live), "dead": len(dead),
                     "dead_bytes": sum(db.values()), "dead_by_class": dict(dc),
                     "dead_bytes_by_class": dict(db), "types": dict(tc),
                     "dead_int_values": dict(ints), "live_int_values": dict(live_ints),
                     **({"dead_addrs": [allocs[i]["addr"] for i in dead]} if keep_dead else {})})
    # resurrection check: is any dead object referenced by a LATER generation's allocation?
    resurrected = 0
    if dead_all:
        for a in allocs:
            for w in words(u.data(a["segment"]), a["payload"], a["size"]):
                j = dead_all.get(w)
                if j is not None and allocs[j]["generation"] < a["generation"]:
                    resurrected += 1
    return {"db": os.path.basename(dbdir.rstrip("/\\")), "interior": interior, "rows": rows,
            "resurrected_refs": resurrected, "top_generation": chain[0]["number"]}


def summarize(res, label=None):
    rows = res["rows"]
    n = len(rows)
    agg_c, agg_b = Counter(), Counter()
    for r in rows:
        agg_c.update(r["dead_by_class"])
        agg_b.update(r["dead_bytes_by_class"])
    tot = sum(r["alloc_bytes"] for r in rows)
    mark = sum(r["mark_bytes"] or 0 for r in rows)
    dead = sum(r["dead_bytes"] for r in rows)
    print(f"== {label or res['db']} gens={n} interior={res['interior']} resurrected_refs={res['resurrected_refs']}")
    print(f"   alloc_bytes={tot} mark_bytes={mark} dead_bytes={dead} ({dead / max(tot, 1):.1%}) "
          f"dead_allocs={sum(r['dead'] for r in rows)} of {sum(r['allocs'] for r in rows)}")
    for k, v in sorted(agg_b.items(), key=lambda kv: -kv[1]):
        print(f"     {k:40s} count={agg_c[k]:8d} bytes={v:10d} per_gen={v / max(n, 1):9.1f}")


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    interior = "--interior" in sys.argv
    out = None
    if "--json" in sys.argv:
        out = sys.argv[sys.argv.index("--json") + 1]
        args = [a for a in args if a != out]
    dbdir = args[0]
    fg = int(args[1]) if len(args) > 1 else None
    lg = int(args[2]) if len(args) > 2 else None
    res = analyse(dbdir, fg, lg, interior)
    summarize(res)
    if out:
        with open(out, "w", encoding="utf-8") as f:
            json.dump(res, f, indent=1)
