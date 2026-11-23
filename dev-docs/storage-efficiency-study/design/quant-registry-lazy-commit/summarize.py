"""Combine mem_attrib_run1.json, mp_commit_n8.json and bench_out.txt into quant_summary.json."""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
REG_MIB = 512.0


def main():
    ma = json.load(open(os.path.join(HERE, "mem_attrib_run1.json"), encoding="utf-8"))
    mp = json.load(open(os.path.join(HERE, "mp_commit_n8.json"), encoding="utf-8"))
    bench = open(os.path.join(HERE, "bench_out.txt"), encoding="utf-8").read()
    out = {"baseline_private_MiB": ma["baseline"]["private_MiB"], "per_db": []}
    for st in ma["steps"]:
        lc = st["lazy_cost_this_db"]
        priv = st["mem_open"]["private_MiB"]
        out["per_db"].append({
            "db": st["db"], "rw": st["rw"],
            "registered_slices": lc["distinct_slices"],
            "registry_resident_pages_today": st.get("registry_resident_pages"),
            "private_at_open_MiB_measured": round(priv, 2),
            "private_at_open_MiB_after_L2_est": round(priv - REG_MIB + lc["two_level_commit_KiB"] / 1024, 2),
            "private_at_open_MiB_after_PG_est": round(priv - REG_MIB + lc["page_commit_KiB"] / 1024, 2),
            "new_private_regions_total_MiB": round(st["new_private_committed_total_MiB"], 2),
            "registry_share_of_new_private": round(REG_MIB / st["new_private_committed_total_MiB"], 4),
            "L2_commit_KiB": lc["two_level_commit_KiB"], "PG_commit_KiB": lc["page_commit_KiB"],
        })
    out["process_lifetime_lazy_cost"] = ma["ever"]
    out["multi_process"] = mp["summary"]
    imp = [r for r in mp["runs"] if r["mode"] == "import"]
    opn = [r for r in mp["runs"] if r["mode"] == "open"]
    ci = sum(sum(r["child_private_MiB"]) / len(r["child_private_MiB"]) for r in imp) / len(imp)
    co = sum(sum(r["child_private_MiB"]) / len(r["child_private_MiB"]) for r in opn) / len(opn)
    out["multi_process"]["child_private_import_MiB"] = round(ci, 2)
    out["multi_process"]["child_private_open_MiB"] = round(co, 2)
    out["multi_process"]["child_private_open_minus_import_MiB"] = round(co - ci, 2)
    rows = {}
    for m in re.finditer(r"segments=(\d+)(.*?)sink=", bench, re.S):
        blk = m.group(2)
        setup = re.search(r"flat  : setup VirtualAlloc\(512MiB commit\) ([\d.]+) us; private \+([\d.]+)", blk)
        chain = re.findall(r"dependent-chain  rand: flat ([\d.]+) L2 ([\d.]+) PG ([\d.]+)", blk)
        thr = re.findall(r"ns/find  rand: flat ([\d.]+) L2 ([\d.]+) PG ([\d.]+)", blk)
        avg = lambda xs, i: round(sum(float(x[i]) for x in xs) / len(xs), 3)
        rows[m.group(1)] = {"flat_setup_us": float(setup.group(1)), "flat_private_MiB": float(setup.group(2)),
                            "latency_ns": {"flat": avg(chain, 0), "L2": avg(chain, 1), "PG": avg(chain, 2)},
                            "throughput_ns": {"flat": avg(thr, 0), "L2": avg(thr, 1), "PG": avg(thr, 2)}}
    out["find_microbench"] = rows
    json.dump(out, open(os.path.join(HERE, "quant_summary.json"), "w", encoding="utf-8"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
