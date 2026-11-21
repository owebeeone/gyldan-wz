"""(a) Size of a freshly created empty database; open vs closed vs reopened."""
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fsmeasure as fm
from gyldan_shared import Catalog

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dbs")


def main():
    path = os.path.join(BASE, "a_empty")
    shutil.rmtree(path, ignore_errors=True)
    os.makedirs(path)
    cat = Catalog(path)
    db = cat.create("empty", log_level="off")
    h = db.get_handle("main")
    print("version after create:", h.version, "change", h.change)
    fm.print_snapshot(fm.snapshot(path), "fresh create, session open")
    db.close()
    fm.print_snapshot(fm.snapshot(path), "after close")
    db = cat.open(name="empty", log_level="off")
    h = db.get_handle("main")
    print("version after reopen:", h.version)
    fm.print_snapshot(fm.snapshot(path), "reopened (open)")
    db.close()
    fm.print_snapshot(fm.snapshot(path), "after second close")
    db = cat.open(name="empty", read_only=True, log_level="off")
    fm.print_snapshot(fm.snapshot(path), "read-only open")
    db.close()
    fm.print_snapshot(fm.snapshot(path), "after read-only close")
    for info in cat.databases():
        print(info)


if __name__ == "__main__":
    main()
