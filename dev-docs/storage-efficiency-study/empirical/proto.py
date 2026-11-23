"""Prototype: check live-readability of files and generation-per-commit mapping."""
from explib import *  # noqa: F401,F403


def main():
    path, cat, db = fresh("proto")
    h = db.get_handle("main")
    print("after create", mark_linear(path), journal_size(path))
    t = now()
    cid = define_schema(h, nprops=1)
    print("define", now() - t, h.version, mark_linear(path), journal_size(path))
    with h.transaction():
        iid = h.create_record("Item", {"p0": 1})
    print("create1", h.version, mark_linear(path), journal_size(path))
    for i in range(5):
        j0, m0 = journal_size(path), list(mark_linear(path).values())[0]["used_linear"]
        with h.transaction():
            h.set(iid, "p0", i + 2)
        j1, m1 = journal_size(path), list(mark_linear(path).values())[0]["used_linear"]
        print("update", i, h.version, "journal +", j1 - j0, "segment +", m1 - m0)
    # no-op transaction
    j0, m0 = journal_size(path), list(mark_linear(path).values())[0]["used_linear"]
    with h.transaction():
        pass
    j1, m1 = journal_size(path), list(mark_linear(path).values())[0]["used_linear"]
    print("noop", h.version, "journal +", j1 - j0, "segment +", m1 - m0)
    # same value write
    j0, m0 = journal_size(path), list(mark_linear(path).values())[0]["used_linear"]
    with h.transaction():
        h.set(iid, "p0", 6)
    j1, m1 = journal_size(path), list(mark_linear(path).values())[0]["used_linear"]
    print("same-value", h.version, "journal +", j1 - j0, "segment +", m1 - m0)
    print(h.record(iid))
    db.close()
    (u, chain), = unit_state(path)
    for r in layout.per_generation(u, chain):
        print(r)
    print("generations", len(chain))


main()
