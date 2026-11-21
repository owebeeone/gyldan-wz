"""Print generation chain and allocation census of a closed database directory."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import layout


def main(dbdir, show_gens=20):
    for u in layout.units(dbdir):
        print("unit root:", os.path.basename(u.root_path))
        print("segments:", {k: os.path.basename(v) for k, v in u.segments.items()})
        print("heads:", u.heads())
        chain = u.chain()
        print("generations:", len(chain), "top:", {k: v for k, v in chain[0].items() if k != "roots"})
        print("top roots:", [hex(r) for r in chain[0]["roots"] if r])
        print("used:", layout.used_bytes(u, chain))
        rows = layout.per_generation(u, chain)
        print("per-generation bytes (first/last):")
        for r in rows[:show_gens]:
            print("  ", r)
        if len(rows) > show_gens:
            print("   ...")
            for r in rows[-show_gens:]:
                print("  ", r)
        c = layout.census(u, chain)
        print("anomalies:", c["anomalies"])
        print(f"{'type':12s} {'count':>8s} {'payload':>10s} {'headers':>10s} {'padding':>9s}")
        for t, (n, p, h, pad) in sorted(c["by_type"].items(), key=lambda kv: -kv[1][1]):
            print(f"{t:12s} {n:8d} {p:10d} {h:10d} {pad:9d}")
        # root file (control segment) allocations
        ctrl = [a for a in u.allocations(0) if not a.get("anomaly")]
        print("control-segment allocations:", len(ctrl), [(a["type"], a["size"]) for a in ctrl[:5]])


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 20)
