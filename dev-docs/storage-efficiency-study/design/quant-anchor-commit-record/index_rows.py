"""Walk the latest Index B+ tree (TreeId 1) of a closed DB; count rows by kind and live nodes.
Shows how many rows of the CURRENT index are per-commit metadata rows that the candidate
moves out (publication, descriptor entries birth/base/creation/touched). Read-only.
Usage: index_rows.py DBDIR [DBDIR...]"""
import json
import os
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import attribute_base as ab  # noqa: E402
import quant  # noqa: E402

DBS = (r"E:\projects\limbo\gyldan-wz\dev-docs\storage-efficiency-study\empirical\dbs")


def walk(db, root, tree_ref, height):
    rows = Counter()
    nodes = Counter()
    meta_only_leaves = 0
    stack = [(tree_ref, height)]
    while stack:
        ref, h = stack.pop()
        n = ref + 40  # tabobj envelope
        first = db.word(ref, 40 + 48)
        level = db.word(ref, 40 + 8)
        cbox = ab.slot_value(db, root, first)
        count = db.word(cbox, 48) if cbox else 0
        nodes["leaf" if level == 0 else "branch"] += 1
        if level == 0:
            kinds = []
            for i in range(count):
                kref = ab.slot_value(db, root, first + 2 + i)
                nums, _ = quant.key_numbers(db, kref)
                k = quant.row_kind(nums)
                kinds.append(k)
                rows[k] += 1
            if kinds and all(k == "publication" or k.startswith("meta:") for k in kinds):
                meta_only_leaves += 1
        else:
            for i in range(count):
                child = ab.slot_value(db, root, first + 66 + i)
                stack.append((child, h - 1))
    return rows, nodes, meta_only_leaves


def main():
    out = {}
    for label in sys.argv[1:]:
        db = ab.Db(os.path.join(DBS, label))
        top = db.top["number"]
        r = db.root(top)
        ref, height, count = r["index"]
        rows, nodes, mol = walk(db, r, ref, height)
        moved = sum(v for k, v in rows.items() if k == "publication" or k.startswith("meta:"))
        out[label] = {"generation": top, "index_entries": count, "rows": dict(rows),
                      "nodes": dict(nodes), "btree_height": height,
                      "rows_moved_out": moved, "rows_after": count - moved,
                      "meta_only_leaf_nodes": mol}
        print(label, json.dumps(out[label]), flush=True)
    with open(os.path.join(HERE, "results", "index_rows.json"), "w") as f:
        json.dump(out, f, indent=1)


if __name__ == "__main__":
    main()
