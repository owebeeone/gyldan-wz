"""Shared helpers for the empirical growth experiments."""
import json
import os
import shutil
import statistics
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.environ.setdefault("GYLDAN_ENABLE_LOGS", "off")

import fsmeasure as fm  # noqa: E402
import layout  # noqa: E402
from gyldan_shared import Catalog  # noqa: E402

DBS = os.path.join(HERE, "dbs")
RESULTS = os.path.join(HERE, "results")
os.makedirs(RESULTS, exist_ok=True)


def fresh(name, db="db", segment_size=None):
    path = os.path.join(DBS, name)
    shutil.rmtree(path, ignore_errors=True)
    os.makedirs(path)
    cat = Catalog(path)
    kwargs = {"log_level": "off"}
    if segment_size:
        kwargs["segment_size"] = segment_size
    database = cat.create(db, **kwargs)
    return path, cat, database


def reopen(cat, db="db", read_only=False):
    return cat.open(name=db, read_only=read_only, log_level="off")


def gydir(path):
    return os.path.join(path, ".gyldan")


def journal_size(path):
    total = 0
    for f in os.listdir(gydir(path)):
        if f.endswith(".jrnl"):
            total += os.path.getsize(os.path.join(gydir(path), f))
    return total


def file_sizes(path):
    out = {}
    for f in os.listdir(gydir(path)):
        p = os.path.join(gydir(path), f)
        if os.path.isfile(p):
            out[f] = os.path.getsize(p)
    return out


def kind_of(fname):
    if fname.endswith(".jrnl"):
        return "journal"
    if fname.endswith(".root.gyldan"):
        return "root"
    if ".s" in fname and fname.endswith(".gyldan"):
        return "segment"
    if fname.endswith(".lock"):
        return "lock"
    return "other"


def sizes_by_kind(path):
    agg = {}
    for f, s in file_sizes(path).items():
        k = kind_of(f)
        agg[k] = agg.get(k, 0) + s
    return agg


def unit_state(path):
    """Decode the (single main) unit's generation chain from the files (works open or closed)."""
    us = layout.units(path)
    out = []
    for u in us:
        chain = u.chain()
        out.append((u, chain))
    return out


def mark_linear(path):
    """Linear allocator position (bytes of segment address space used) for each unit."""
    res = {}
    for u, chain in unit_state(path):
        used = layout.used_bytes(u, chain)
        res[os.path.basename(u.root_path)] = used
    return res


def summarize(values):
    if not values:
        return {}
    v = sorted(values)
    return {"n": len(v), "mean": statistics.fmean(v), "median": statistics.median(v),
            "min": v[0], "max": v[-1], "p10": v[len(v) // 10], "p90": v[(len(v) * 9) // 10],
            "stdev": statistics.pstdev(v) if len(v) > 1 else 0.0}


def save(name, obj):
    p = os.path.join(RESULTS, name + ".json")
    with open(p, "w") as f:
        json.dump(obj, f, indent=1, default=str)
    return p


def now():
    return time.perf_counter()


def define_schema(handle, name="Item", nprops=1, ptype="number"):
    props = {f"p{i}": ptype for i in range(nprops)}
    with handle.transaction():
        cid = handle.define_concept(name, props)
    return cid


def gen_census(path, since_generation):
    """Census by type of allocations with generation >= since_generation (single unit)."""
    (u, chain), = unit_state(path)
    c = layout.census(u, chain, since_generation=since_generation)
    return c
