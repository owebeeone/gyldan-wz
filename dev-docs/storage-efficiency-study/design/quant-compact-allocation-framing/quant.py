"""Quantify 'compact-allocation-framing' by re-laying out every allocation of the measured databases.

Read-only on the databases. For each database:
  1. Walk every allocation (64 B AllocationHeader prefix) in segment order up to the newest mark,
     using the empirical decoder (empirical/layout.py).
  2. Replay the bump allocator (allocation.h:81-135: payload = round_up(cursor + prefix, max(8, align)),
     move to the next segment at first_object=4096 when payload+size > capacity) under several cost
     models, and check that the 'before' replay reproduces every real payload address and every
     descriptor mark exactly.
  3. Assign allocations to commits by the real descriptor marks, and report bytes per commit
     (linear address space, (seg-1)*capacity + offset, same as layout.per_generation) before/after.

Cost models (cumulative):
  before        today: 64 B prefix, 40 B object-table envelope, 32 B radix header, 168 B descriptor,
                8 B engine blob length word
  p16           16 B allocation prefix only
  p16_env8      + envelope reduced to 8 B (created only; offset implied for align <= 8; no encoded_self)
  candidate     + radix node header 32 -> 16 B, descriptor 168 -> 40 + 8*nonnull_roots,
                engine Blob length word dropped (-8 B per engine value blob)
  cand_desc32   as candidate but descriptor 32 + 8*nonnull (bitmap folded into the kind word)
"""
import json
import os
import sys
from collections import Counter, defaultdict

EMP = r"E:\projects\limbo\gyldan-wz\dev-docs\storage-efficiency-study\empirical"
sys.path.insert(0, EMP)
import layout  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
os.makedirs(OUT, exist_ok=True)
FIRST = 4096
be = layout.be

MODELS = ["before", "p16", "p16_env8", "candidate", "cand_desc32"]


def walk(u):
    """All allocations (segments >= 1) up to the newest mark, with structural facts per allocation."""
    chain = u.chain()
    top = chain[0]
    nonnull = {c["address"]: sum(1 for r in c["roots"] if r) for c in chain}
    out = []
    for seg in sorted(u.segments):
        if seg > top["mark_segment"]:
            break
        end = top["mark_offset"] if seg == top["mark_segment"] else None
        d = u.data(seg)
        for a in u.allocations(seg, end=end):
            if a.get("anomaly"):
                raise RuntimeError(f"anomaly {a}")
            t = a["type"]
            p = a["payload"]
            env = 0
            blob = False
            if t.startswith("tabobj") or t.startswith("bytes"):
                env = be(d, p + 24)  # Header.offset == offsetof(E, object) / byte prefix length
                if t.startswith("bytes") and be(d, p + 40) == a["size"] - 48:
                    blob = True  # engine Blob: Word length + value (storage.h:221-234)
            radix = 1 if a["radix"] else 0
            desc_nn = None
            if t == "gen_descriptor":
                desc_nn = nonnull.get((seg << 48) | p)
                if desc_nn is None:  # descriptor not in chain (should not happen)
                    desc_nn = 16
            out.append({"seg": seg, "payload": p, "size": a["size"], "align": a["align"], "type": t,
                        "gen": a["generation"], "env": env, "blob": blob, "radix": radix,
                        "desc_nn": desc_nn})
    return chain, out


def model_cost(a, model):
    """(prefix bytes, payload bytes) of allocation a under model."""
    size = a["size"]
    if model == "before":
        return 64, size
    prefix = 16
    if model == "p16":
        return prefix, size
    if a["env"]:
        if a["align"] > 8 or a["env"] != 40:
            new_env = 16 + ((a["env"] - 40) if a["env"] > 40 else 0)  # keep offset when over-aligned
        else:
            new_env = 8
        size -= a["env"] - new_env
    if model == "p16_env8":
        return prefix, size
    if a["radix"]:
        size -= 16
    if a["blob"]:
        size -= 8
    if a["desc_nn"] is not None:
        base = 40 if model == "candidate" else 32
        size = base + 8 * a["desc_nn"]
    return prefix, size


def simulate(allocs, model, cap):
    """Replay the bump allocator; returns list of (seg, payload, end) per allocation."""
    seg, cur = 1, FIRST
    res = []
    for a in allocs:
        prefix, size = model_cost(a, model)
        al = max(8, a["align"])
        while True:
            payload = (cur + prefix + al - 1) & ~(al - 1)
            if payload <= cap and size <= cap - payload:
                break
            seg, cur = seg + 1, FIRST
        res.append((seg, payload, payload + size))
        cur = payload + size
    return res


def lin(cap, seg, off):
    return (seg - 1) * cap + off


def analyse(dbdir, label):
    (u,) = layout.units(dbdir)
    cap = u.capacity()
    chain, allocs = walk(u)
    gens = list(reversed(chain))  # oldest first
    # real marks, linear
    marks = [(g["number"], lin(cap, g["mark_segment"], g["mark_offset"])) for g in gens]
    sims = {m: simulate(allocs, m, cap) for m in MODELS}
    # validate 'before' replay
    mism = sum(1 for a, s in zip(allocs, sims["before"]) if (a["seg"], a["payload"]) != (s[0], s[1]))
    # assign allocations to commits by real mark: alloc i belongs to first generation whose mark >= its end
    ends_before = [lin(cap, s[0], s[2]) for s in sims["before"]]
    owner = []
    gi = 0
    for e in ends_before:
        while gi < len(marks) and marks[gi][1] < e:
            gi += 1
        owner.append(gi)
    # last allocation index per generation
    last_idx = {}
    for i, g in enumerate(owner):
        last_idx[g] = i
    mark_check = 0
    for gi_, (num, m) in enumerate(marks):
        if gi_ in last_idx and ends_before[last_idx[gi_]] != m:
            mark_check += 1
    # new marks per generation per model
    new_marks = {}
    for m in MODELS:
        ends = [lin(cap, s[0], s[2]) for s in sims[m]]
        prev = lin(cap, 1, FIRST)
        mk = []
        for gi_ in range(len(marks)):
            if gi_ in last_idx:
                prev = ends[last_idx[gi_]]
            mk.append(prev)
        new_marks[m] = mk
    # per-generation component tallies (before model)
    comp = defaultdict(lambda: Counter())
    for i, a in enumerate(allocs):
        c = comp[owner[i]]
        c["allocs"] += 1
        c["prefix_bytes_before"] += 64
        if a["env"]:
            c["envelopes"] += 1
            c["envelope_bytes_before"] += a["env"]
        if a["radix"]:
            c["radix_nodes"] += 1
        if a["blob"]:
            c["engine_blobs"] += 1
        if a["desc_nn"] is not None:
            c["descriptors"] += 1
            c["descriptor_nonnull_roots"] += a["desc_nn"]
        c["type:" + a["type"]] += 1
        c["bytes_type:" + a["type"]] += 64 + a["size"]
    rows = []
    for gi_, (num, m) in enumerate(marks):
        if gi_ == 0:
            continue
        r = {"generation": num}
        for mdl in MODELS:
            r[mdl] = new_marks[mdl][gi_] - new_marks[mdl][gi_ - 1]
        r["real"] = m - marks[gi_ - 1][1]
        r["components"] = dict(comp[gi_])
        rows.append(r)
    final = {}
    for mdl in MODELS:
        s = sims[mdl][-1]
        final[mdl] = {"mark_segment": s[0], "mark_offset": s[2],
                      "segment_files": s[0], "segment_file_bytes": s[0] * cap,
                      "used_linear_from_first_object": lin(cap, s[0], s[2]) - FIRST}
    return {"label": label, "capacity": cap, "allocations": len(allocs), "replay_mismatches": mism,
            "mark_mismatches": mark_check, "generations": len(marks), "rows": rows, "final": final}


def summarise(rows, lo, hi):
    sel = [r for r in rows if lo <= r["generation"] <= hi]
    n = len(sel)
    out = {"commits": n, "first": lo, "last": hi}
    for mdl in MODELS + ["real"]:
        vals = sorted(r[mdl] for r in sel)
        out[mdl] = {"mean": sum(vals) / n, "median": vals[n // 2], "total": sum(vals)}
    comps = Counter()
    for r in sel:
        comps.update(r["components"])
    out["components_per_commit"] = {k: v / n for k, v in sorted(comps.items())}
    return out


if __name__ == "__main__":
    dbdir, label = sys.argv[1], sys.argv[2]
    res = analyse(dbdir, label)
    ranges = [tuple(map(int, x.split("-"))) for x in sys.argv[3:]]
    res["summaries"] = [summarise(res["rows"], lo, hi) for lo, hi in ranges]
    with open(os.path.join(OUT, label + ".json"), "w") as f:
        json.dump(res, f, indent=1)
    print(f"[{label}] allocations={res['allocations']} replay_mismatches={res['replay_mismatches']} "
          f"mark_mismatches={res['mark_mismatches']} generations={res['generations']}")
    for s in res["summaries"]:
        print(f"  gens {s['first']}-{s['last']} ({s['commits']} commits): " + "  ".join(
            f"{m}={s[m]['mean']:.0f}" for m in MODELS + ["real"]))
        cp = s["components_per_commit"]
        print("    per commit: allocs %.1f envelopes %.1f radix %.1f blobs %.1f descriptors %.2f" % (
            cp.get("allocs", 0), cp.get("envelopes", 0), cp.get("radix_nodes", 0),
            cp.get("engine_blobs", 0), cp.get("descriptors", 0)))
    for m in MODELS:
        print(f"  final {m}: {res['final'][m]}")
