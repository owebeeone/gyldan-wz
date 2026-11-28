"""Drive bench.exe over a set of (bplus, radix) layouts and append JSONL.

One process per run, a fresh database directory per run. Within each
repetition every layout runs once; the order reverses on alternate repetitions
so that drift and background load do not favour one end of the list.

Examples:
  python run_sweep.py --tag coarse --bplus 4,8,16,32,64 --radix 8,16,32,64,128
  python run_sweep.py --tag hone --layouts 12:28,14:32,16:36 --reps 3
"""

import argparse
import itertools
import json
import os
import shutil
import stat
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
# The database goes on the system volume (NTFS); the workspace volume is ReFS.
DEFAULT_ROOT = Path(tempfile.gettempdir()) / "gyldan-node-size-sweep"


def remove_tree(path: Path) -> None:
    def force(function, target, _):
        os.chmod(target, stat.S_IWRITE)
        function(target)

    # A scanner or indexer can hold a fresh file for a moment; retry, and never
    # let a leftover directory stop the sweep (each run uses its own directory).
    for attempt in range(5):
        if not path.exists():
            return
        try:
            shutil.rmtree(path, onerror=force)
        except OSError:
            time.sleep(0.5 * (attempt + 1))


def numbers(text: str) -> list[int]:
    return [int(part) for part in text.split(",") if part]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--tag", required=True, help="results/<tag>.jsonl")
    parser.add_argument("--bplus", type=numbers, default=[])
    parser.add_argument("--radix", type=numbers, default=[])
    parser.add_argument("--layouts", default="", help="explicit b:r,b:r list")
    parser.add_argument("--segment-kib", type=int, default=256)
    parser.add_argument("--seconds", type=float, default=15.0)
    parser.add_argument("--preload", type=int, default=1000)
    parser.add_argument("--seed", type=int, default=1234)
    parser.add_argument("--fixed-txns", type=int, default=0)
    parser.add_argument("--reps", type=int, default=1)
    parser.add_argument("--root", type=Path, default=DEFAULT_ROOT)
    args = parser.parse_args()

    layouts = [tuple(int(n) for n in item.split(":")) for item in args.layouts.split(",") if item]
    layouts += list(itertools.product(args.bplus, args.radix))
    if not layouts:
        parser.error("no layouts")

    results = HERE / "results"
    results.mkdir(exist_ok=True)
    out = results / f"{args.tag}.jsonl"
    started = time.time()
    total = len(layouts) * args.reps
    done = 0
    for rep in range(args.reps):
        order = layouts if rep % 2 == 0 else list(reversed(layouts))
        for bplus, radix in order:
            # Same seed for every layout in a repetition, a new one per repetition.
            seed = args.seed + rep
            place = args.root / f"{args.tag}-{rep}-{bplus}-{radix}"
            command = [
                str(HERE / "bench.exe"), str(place), str(bplus), str(radix),
                str(args.segment_kib), str(args.seconds), str(args.preload),
                str(seed), str(args.fixed_txns),
            ]
            try:
                run = subprocess.run(command, capture_output=True, text=True, timeout=1800)
            except subprocess.TimeoutExpired:
                run = subprocess.CompletedProcess(command, -1, "", "timeout")
            done += 1
            line = run.stdout.strip()
            try:
                record = json.loads(line)
            except json.JSONDecodeError:
                record = {"bplus": bplus, "radix": radix, "segment_kib": args.segment_kib,
                          "failed": True, "stdout": line}
            record.update(rep=rep, tag=args.tag, exit=run.returncode,
                          stderr=run.stderr.strip()[-400:])
            with out.open("a", encoding="utf-8") as stream:
                stream.write(json.dumps(record) + "\n")
            print(f"[{done}/{total} {time.time() - started:6.0f}s] b={bplus} r={radix} "
                  f"txn/s={record.get('txn_per_s')} "
                  f"used/txn={record.get('used_bytes_per_txn')} "
                  f"exit={run.returncode} {run.stderr.strip()[-120:]}", flush=True)
            remove_tree(place)
    return 0


if __name__ == "__main__":
    sys.exit(main())
