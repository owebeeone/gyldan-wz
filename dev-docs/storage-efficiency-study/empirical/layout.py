"""Read-only decoder for Gyldan Shared mapped files (root heads, generation chain, allocations).

Formats taken from:
  gyldan-mapped/include/gyldan/mapped/types.h (first_object=4096, head_offsets {512,4096})
  gyldan-mapped/include/gyldan/mapped/root_codec.h (head: seq@0, magic@8, generation@16, address@24)
  gyldan-generations/include/gyldan/generations/types.h (AllocationHeader 64 B, big-endian words)
  gyldan-generations/include/gyldan/generations/descriptor.h (GenerationDescriptor 168 B)
"""
import glob
import os
import re
import struct
from collections import Counter, defaultdict

ALLOC_MAGIC = bytes.fromhex("67796c67616c6c31")  # gylgall1
GEN_MAGIC = 0x67796C6767656E31  # gylggen1
HEAD_MAGIC = 0x67796C6865616432  # gylhead2
FIRST_OBJECT = 4096
ROOT_FIRST_OBJECT = 8192
OFFSET_MASK = (1 << 48) - 1


def be(data, at):
    return struct.unpack_from(">Q", data, at)[0]


def type_name(word):
    if word == 0:
        return "<none>"
    raw = word.to_bytes(8, "big").lstrip(b"\0")
    try:
        return raw.decode("ascii")
    except UnicodeDecodeError:
        return hex(word)


class Unit:
    """One unit/working set: a root file plus numbered segment files."""

    def __init__(self, root_path):
        self.root_path = root_path
        base = root_path[: -len(".root.gyldan")]
        self.prefix = base
        self.segments = {}
        for p in glob.glob(glob.escape(base) + ".s*.gyldan"):
            m = re.search(r"\.s([0-9a-fA-F]+)\.gyldan$", p)
            if m:
                self.segments[int(m.group(1), 16)] = p
        self._cache = {}

    def data(self, segment):
        if segment not in self._cache:
            path = self.root_path if segment == 0 else self.segments[segment]
            with open(path, "rb") as f:
                self._cache[segment] = f.read()
        return self._cache[segment]

    def heads(self):
        root = self.data(0)
        out = []
        for off in (512, 4096):
            seq = be(root, off)
            if seq and be(root, off + 8) == HEAD_MAGIC:
                out.append({"sequence": seq, "generation": be(root, off + 16),
                            "address": be(root, off + 24)})
        return sorted(out, key=lambda h: -h["sequence"])

    def descriptor(self, address):
        seg, off = address >> 48, address & OFFSET_MASK
        d = self.data(seg)
        if be(d, off) != GEN_MAGIC:
            raise ValueError(f"no descriptor at seg {seg} off {off:#x}")
        return {"address": address, "number": be(d, off + 8), "previous": be(d, off + 16),
                "mark_segment": be(d, off + 24), "mark_offset": be(d, off + 32),
                "roots": [be(d, off + 40 + 8 * i) for i in range(16)]}

    def chain(self):
        """Generation descriptors newest first."""
        heads = self.heads()
        if not heads:
            return []
        out = []
        addr = heads[0]["address"]
        while addr:
            desc = self.descriptor(addr)
            out.append(desc)
            addr = desc["previous"]
        return out

    def capacity(self):
        if not self.segments:
            return None
        return os.path.getsize(self.segments[min(self.segments)])

    def allocations(self, segment, start=None, end=None):
        """Walk allocation headers in [start, end) of one segment file."""
        d = self.data(segment)
        off = (ROOT_FIRST_OBJECT if segment == 0 else FIRST_OBJECT) if start is None else start
        end = len(d) if end is None else end
        out = []
        while off + 64 <= end:
            nxt = d.find(ALLOC_MAGIC, off, end)
            if nxt < 0:
                break
            gap = nxt - off
            if gap and d.count(0, off, nxt) != gap:
                out.append({"anomaly": True, "at": off, "gap": gap})
            size, align, typ, gen, valid = (be(d, nxt + 8), be(d, nxt + 16), be(d, nxt + 24),
                                            be(d, nxt + 32), be(d, nxt + 40))
            payload = nxt + 64
            tname = type_name(typ)
            occ = None
            node_at = None
            if tname == "tabobj" and size >= 40:
                # object-table Envelope: Header{type,size,created,offset} + encoded_self + T
                tname = "tabobj:" + type_name(be(d, payload))
                if tname == "tabobj:radix":
                    node_at = payload + 40
            elif tname == "radix":
                node_at = payload
            elif tname == "<none>" and size >= 8:
                inner = be(d, payload)
                if inner == GEN_MAGIC:
                    tname = "gen_descriptor"
                elif type_name(inner) == "bytes":
                    tag = type_name(be(d, payload + 40)) if size >= 48 else ""
                    tname = "bytes:" + (tag if tag.isalpha() else "raw")
            if node_at is not None:
                kind = be(d, node_at)
                if kind == 0x677972786C656166:  # leaf: header(32) + present bitmap + entries
                    esz = be(d, node_at + 16)
                    words = max(1, (size - (40 if tname.startswith("tabobj") else 0) - 32) // (esz * 64 + 8))
                    bits = sum(bin(be(d, node_at + 32 + 8 * w)).count("1") for w in range(words))
                    occ = ("leaf", be(d, node_at + 8), esz, bits)
                elif kind == 0x6779727862726368:  # branch: header(32) + 64 children
                    kids = sum(1 for c in range(64) if be(d, node_at + 32 + 8 * c))
                    occ = ("branch", be(d, node_at + 8), 8, kids)
            out.append({"header": nxt, "payload": payload, "size": size, "align": align,
                        "type": tname, "generation": gen, "valid": valid,
                        "padding": gap, "segment": segment, "radix": occ})
            off = payload + size
        return out


def units(dbdir):
    gy = os.path.join(dbdir, ".gyldan")
    return [Unit(p) for p in sorted(glob.glob(os.path.join(gy, "*.root.gyldan")))]


def used_bytes(unit, chain=None):
    """Address space consumed up to current mark: sum over segments of (end-first_object)."""
    chain = chain if chain is not None else unit.chain()
    if not chain:
        return None
    top = chain[0]
    cap = unit.capacity()
    seg, off = top["mark_segment"], top["mark_offset"]
    total = (seg - 1) * (cap - FIRST_OBJECT) + (off - FIRST_OBJECT)
    return {"generation": top["number"], "mark_segment": seg, "mark_offset": off,
            "used_linear": total, "capacity": cap}


def linear(cap, seg, off):
    return (seg - 1) * cap + off


def per_generation(unit, chain=None):
    """For each generation: bytes between previous mark and this mark (linear address space)."""
    chain = chain if chain is not None else unit.chain()
    cap = unit.capacity()
    rows = []
    for newer, older in zip(chain, chain[1:]):
        a = linear(cap, older["mark_segment"], older["mark_offset"])
        b = linear(cap, newer["mark_segment"], newer["mark_offset"])
        rows.append({"generation": newer["number"], "bytes": b - a,
                     "from": (older["mark_segment"], older["mark_offset"]),
                     "to": (newer["mark_segment"], newer["mark_offset"])})
    rows.reverse()
    return rows


def census(unit, chain=None, since_generation=None):
    """Allocation census (by type) across all segments up to the current mark."""
    chain = chain if chain is not None else unit.chain()
    top = chain[0]
    by_type = defaultdict(lambda: [0, 0, 0, 0])  # count, payload, header, padding
    by_gen = defaultdict(lambda: [0, 0, 0])
    anomalies = 0
    for seg in sorted(unit.segments):
        if seg > top["mark_segment"]:
            break
        end = top["mark_offset"] if seg == top["mark_segment"] else None
        for a in unit.allocations(seg, end=end):
            if a.get("anomaly"):
                anomalies += 1
                continue
            if since_generation is not None and a["generation"] < since_generation:
                continue
            t = by_type[a["type"]]
            t[0] += 1
            t[1] += a["size"]
            t[2] += 64
            t[3] += a["padding"]
            g = by_gen[a["generation"]]
            g[0] += 1
            g[1] += a["size"] + 64 + a["padding"]
    return {"by_type": dict(by_type), "by_generation": dict(by_gen), "anomalies": anomalies}


def size_histogram(unit, chain=None, since_generation=None):
    chain = chain if chain is not None else unit.chain()
    top = chain[0]
    hist = Counter()
    for seg in sorted(unit.segments):
        if seg > top["mark_segment"]:
            break
        end = top["mark_offset"] if seg == top["mark_segment"] else None
        for a in unit.allocations(seg, end=end):
            if a.get("anomaly"):
                continue
            if since_generation is not None and a["generation"] < since_generation:
                continue
            hist[(a["type"], a["size"])] += 1
    return hist
