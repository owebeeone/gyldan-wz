"""Build a second, unrelated database ("other") whose files can be dropped into another
database's .gyldan folder to raise the folder's file count F without touching the target.

Usage: make_other.py SNAPSHOT_N [SNAPSHOT_N...]
Creates dbs/other_build with database "other" (64 KiB segments), grows it with one-property
commits and, each time the segment count reaches a requested N, closes it and copies its
non-lock files to dbs/other_N/ (then reopens and continues).
"""
import os
import shutil
import sys

os.environ["GYLDAN_ENABLE_LOGS"] = "off"
HERE = os.path.dirname(os.path.abspath(__file__))
from gyldan_shared import Catalog  # noqa: E402

LONG = "\\\\?\\"


def lp(p):
    p = os.path.abspath(p)
    return p if p.startswith(LONG) else LONG + p


def _force(func, path, exc):
    os.chmod(path, 0o666)
    func(path)


def rmtree(path):
    if os.path.exists(lp(path)):
        shutil.rmtree(lp(path), onexc=_force)


def segs(gy):
    return sum(1 for n in os.listdir(lp(gy)) if n.endswith(".gyldan") and ".s0" in n)


def main():
    wanted = sorted(int(x) for x in sys.argv[1:])
    path = os.path.join(HERE, "dbs", "other_build")
    rmtree(path)
    os.makedirs(path)
    cat = Catalog(path)
    db = cat.create("other", segment_size=65536, log_level="off")
    h = db.get_handle("main")
    with h.transaction():
        h.define_concept("Thing", {"q": "number"})
    with h.transaction():
        iid = h.create_record("Thing", {"q": 0})
    gy = os.path.join(path, ".gyldan")
    c = 0
    while wanted:
        with h.transaction():
            h.set(iid, "q", c)
        c += 1
        n = segs(gy)
        if n >= wanted[0]:
            db.close()
            out = os.path.join(HERE, "dbs", f"other_{wanted[0]}")
            rmtree(out)
            os.makedirs(out)
            for name in os.listdir(lp(gy)):
                if not name.startswith(".gyldan-"):
                    shutil.copy2(lp(os.path.join(gy, name)), lp(os.path.join(out, name)))
            print(f"snapshot N={n} files={len(os.listdir(lp(out)))} after {c} commits", flush=True)
            wanted.pop(0)
            if wanted:
                db = cat.open(name="other", read_only=False, log_level="off")
                h = db.get_handle("main")
                iid = list(h.instances_of(h.concept_id("Thing")))[0].get_instance_id()
    print("done")


if __name__ == "__main__":
    main()
