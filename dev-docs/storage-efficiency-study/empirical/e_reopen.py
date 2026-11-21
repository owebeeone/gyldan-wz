"""(e) Does close/reopen change size? (sealing, checkpoint, compaction, working-set replacement)

Builds K instances + U single-property updates, then cycles close/open (writable and read-only),
recording every file (logical/alloc), the generation chain top, segment seal status, journal size.
"""
import os
import struct
import sys

from explib import *  # noqa: F401,F403

SEAL_MAGIC = bytes.fromhex("67796c7365616c31")  # gylseal1


def seal_status(path):
    out = {}
    gy = gydir(path)
    for f in sorted(os.listdir(gy)):
        if kind_of(f) != "segment":
            continue
        with open(os.path.join(gy, f), "rb") as fh:
            head = fh.read(4096)
        k = head.find(b"gylseg0")
        seal = head[k + 32:k + 80]
        if seal[:8] == SEAL_MAGIC:
            used = struct.unpack(">Q", seal[8:16])[0]
            gen = struct.unpack(">Q", seal[24:32])[0]
            out[f[-30:]] = {"sealed": True, "used_len": used, "generation": gen}
        else:
            out[f[-30:]] = {"sealed": False}
    return out


def state(path, tag):
    snap = fm.snapshot(path)
    tops = []
    for u, chain in unit_state(path):
        tops.append({"root": os.path.basename(u.root_path)[-40:], "generation": chain[0]["number"],
                     "mark": (chain[0]["mark_segment"], chain[0]["mark_offset"]),
                     "segments": len(u.segments)})
    lg, al, od = fm.totals(snap, exclude_logs=False)
    s = {"tag": tag, "files": {k: v[:2] for k, v in snap.items()}, "total_logical": lg, "total_alloc": al,
         "units": tops, "seals": seal_status(path), "journal": journal_size(path)}
    print(f"-- {tag}: files={len(snap)} logical={lg} alloc={al} journal={s['journal']} units={tops}")
    print(f"   seals={s['seals']}")
    return s


def main():
    k = int(sys.argv[1]) if len(sys.argv) > 1 else 100
    updates = int(sys.argv[2]) if len(sys.argv) > 2 else 50
    path, cat, db = fresh(f"e_reopen_k{k}")
    h = db.get_handle("main")
    define_schema(h, nprops=1)
    ids = []
    with h.transaction():
        for i in range(k):
            ids.append(h.create_record("Item", {"p0": i}))
    for i in range(updates):
        with h.transaction():
            h.set(ids[i % k], "p0", 10000 + i)
    states = [state(path, "open after build")]
    db.close()
    states.append(state(path, "closed #1"))
    for cycle in range(3):
        db = reopen(cat)
        states.append(state(path, f"reopened writable #{cycle + 1}"))
        db.close()
        states.append(state(path, f"closed after writable reopen #{cycle + 1}"))
    db = reopen(cat)
    h = db.get_handle("main")
    with h.transaction():
        h.set(ids[0], "p0", -1)
    states.append(state(path, "after 1 commit post-reopen"))
    db.close()
    states.append(state(path, "closed after post-reopen commit"))
    db = reopen(cat, read_only=True)
    h = db.get_handle("main")
    print("read-only value", h.record(ids[0])["properties"])
    states.append(state(path, "read-only open"))
    db.close()
    states.append(state(path, "closed after read-only"))
    # list any files that appeared/disappeared across the run
    first, last = set(states[0]["files"]), set(states[-1]["files"])
    print("files added:", sorted(last - first))
    print("files removed:", sorted(first - last))
    print("saved", save(f"e_reopen_k{k}", states))


if __name__ == "__main__":
    main()
