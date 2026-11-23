"""Empty-database footprint and 50-update growth vs configured segment_size."""
from explib import *  # noqa: F401,F403


def main():
    for seg in (65536, 262144, 1 << 20, None, 16 << 20):
        label = f"a2_seg{seg or 'default'}"
        try:
            path, cat, db = fresh(label, segment_size=seg)
        except Exception as e:  # noqa: BLE001
            print(label, "create failed:", type(e).__name__, e)
            continue
        h = db.get_handle("main")
        empty = sizes_by_kind(path)
        used0 = list(mark_linear(path).values())[0]["used_linear"]
        define_schema(h, nprops=1)
        with h.transaction():
            iid = h.create_record("Item", {"p0": 0})
        for i in range(50):
            with h.transaction():
                h.set(iid, "p0", i + 1)
        db.close()
        after = sizes_by_kind(path)
        used = list(mark_linear(path).values())[0]["used_linear"]
        snap = fm.snapshot(path)
        print(f"{label:16s} empty files={empty} used_after_bootstrap={used0} | after schema+1+50 updates: "
              f"files={after} total={sum(after.values())} used_linear={used} "
              f"segfiles={sum(1 for f in snap if f.endswith('.gyldan') and '.s0' in f)}")


if __name__ == "__main__":
    main()
