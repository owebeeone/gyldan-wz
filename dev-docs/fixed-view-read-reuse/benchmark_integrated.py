"""Paired Windows Release qualification for main / alpha.

Run with the Python interpreter from the freshly built Shared Py test
environment. Give its site-packages directory to --package-root.
"""
import argparse
from collections import Counter
from contextlib import contextmanager, nullcontext
import hashlib
import json
from pathlib import Path
import platform
import random
from statistics import median
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import perf_counter_ns


class Sample:
    number: int
    text: str


class Mixed:
    number: int


def _package_identity(package_root):
    import gyldan
    import gyldan_core
    import gyldan_shared
    from gyldan_shared import _native

    paths = {
        module.__name__: Path(module.__file__).resolve()
        for module in (gyldan, gyldan_core, gyldan_shared, _native)
    }
    for name, path in paths.items():
        if not path.is_relative_to(package_root):
            raise RuntimeError(f"{name} loaded from {path}, outside {package_root}")
    return {
        "executable": sys.executable,
        "python": platform.python_version(),
        "platform": platform.platform(),
        "package_paths": {name: str(path) for name, path in paths.items()},
        "native_sha256": hashlib.sha256(paths[_native.__name__].read_bytes()).hexdigest(),
    }


def _seed(database, rows):
    from gyldan import ObjectHandle, instance_id

    live = ObjectHandle(database.get_handle("main"))
    with live.transaction():
        sample = live.define(Sample)
        mixed = live.define(Mixed)
        mixed.properties["source"] = live.create(
            "property", name="source", property_type="concept_instance", required=False,
            target_concept=sample,
        )
        mixed.properties["scores"] = live.create(
            "property", name="scores", property_type="bigint", required=False,
            shape="list", element_type="bigint",
        )
    with live.transaction():
        samples = [live.create(sample, number=number, text=text) for number, text in rows]
        mixed_ids = [
            instance_id(live.create(mixed, number=i, source=source, scores=[i, i + 1]))
            for i, source in enumerate(samples[:128])
        ]
    return list(map(instance_id, samples)), mixed_ids


def _scalars(row):
    return row.number, row.text


def _mixed(row):
    return row.number, row.source.number, tuple(row.scores)


def _points(owner, identities, decode):
    return [decode(owner.get(identity)) for identity in identities]


def _execute(owner, read, scoped):
    if not scoped:
        return read()
    with owner._fixed_read_scope() as admitted:
        actual = read()
    if not admitted:
        raise AssertionError("fixed Release benchmark scope declined")
    return actual


def _timed(owner, read, scoped):
    start = perf_counter_ns()
    actual = _execute(owner, read, scoped)
    elapsed_ms = (perf_counter_ns() - start) / 1e6
    return actual, elapsed_ms


@contextmanager
def _model_calls(backend):
    counts = Counter()
    original = backend._core

    def track(operation, *args):
        counts[operation] += 1
        return original(operation, *args)

    backend._core = track
    try:
        yield counts
    finally:
        del backend._core


def _samples(workloads, worker_number, pairs):
    results = {}
    for name, prepare, expected in workloads:
        times = {"baseline": [], "scope": []}
        fetches = {"baseline": [], "scope": []}
        for pair in range(pairs):
            order = ("scope", "baseline") if (worker_number + pair) % 2 else ("baseline", "scope")
            for arm in order:
                with prepare() as (database, owner, read):
                    before = database.read_index_statistics()["fetches"]
                    actual, elapsed = _timed(owner, read, arm == "scope")
                    after = database.read_index_statistics()["fetches"]
                assert actual == expected, (name, arm, pair)
                times[arm].append(elapsed)
                fetches[arm].append(after - before)
        if name in ("warm_point", "warm_scan"):
            assert not any(delta for deltas in fetches.values() for delta in deltas), name
        if name == "cold_session_128":
            assert all(delta > 0 for deltas in fetches.values() for delta in deltas), name
        results[name] = {"ms": times, "fetch_deltas": fetches}

    # These runs are separate from all the elapsed samples.
    for name, prepare, expected in workloads:
        calls = {}
        for arm in ("baseline", "scope"):
            with prepare() as (_, owner, read), _model_calls(owner._backend) as counts:
                actual = _execute(owner, read, arm == "scope")
            assert actual == expected, (name, arm)
            calls[arm] = dict(counts)
        results[name]["model_calls"] = calls
    return results


def _worker(worker_number, pairs, package_root):
    from gyldan import ObjectHandle, query
    from gyldan_shared import Catalog

    identity = _package_identity(package_root)
    rows = [(1000 + i, f"record-{i:08d}") for i in range(1000)]
    order = random.Random(49).sample(range(len(rows)), len(rows))
    with TemporaryDirectory(prefix="gyldan-fixed-integrated-") as temporary:
        catalog = Catalog(Path(temporary) / "catalog")
        with catalog.create("time") as writer:
            sample_ids, mixed_ids = _seed(writer, rows)

        with catalog.open(name="time", read_only=True) as database:
            live = database.get_handle("main")
            owner = ObjectHandle(live.snapshot(committed=True))
            selection = query(owner.get_class("Sample"))
            shuffled_ids = [sample_ids[i] for i in order]
            shuffled_rows = [rows[i] for i in order]
            mixed_rows = [(i, rows[i][0], (i, i + 1)) for i in range(len(mixed_ids))]

            def point():
                return _points(owner, shuffled_ids, _scalars)

            def scan():
                return [_scalars(row) for row in selection]

            def short():
                return _points(owner, shuffled_ids[:8], _scalars)

            def mixed():
                return _points(owner, mixed_ids, _mixed)

            def cold_point(source_database, identities):
                fresh = ObjectHandle(source_database.get_handle("main").snapshot(committed=True))
                return source_database, fresh, lambda: _points(fresh, identities, _scalars)

            def cold_typed_point():
                # A fresh typed owner and backend share the already warm engine read index.
                return nullcontext(cold_point(database, shuffled_ids))

            @contextmanager
            def cold_session_point():
                # Session and snapshot setup are outside the measured batch.
                with catalog.open(name="time", read_only=True) as fresh_database:
                    yield cold_point(fresh_database, shuffled_ids[:128])

            workloads = [
                ("warm_point", lambda: nullcontext((database, owner, point)), shuffled_rows),
                ("warm_scan", lambda: nullcontext((database, owner, scan)), rows),
                ("warm_short_8", lambda: nullcontext((database, owner, short)), shuffled_rows[:8]),
                ("warm_mixed_128", lambda: nullcontext((database, owner, mixed)), mixed_rows),
                ("cold_typed_point", cold_typed_point, shuffled_rows),
                ("cold_session_128", cold_session_point, shuffled_rows[:128]),
            ]
            for read, expected in ((point, shuffled_rows), (scan, rows), (mixed, mixed_rows)):
                for scoped in (False, True):
                    assert _execute(owner, read, scoped) == expected

            stats = database.read_index_statistics()
            assert stats["built"] and stats["enabled"]
            results = _samples(workloads, worker_number, pairs)

    return {"worker": worker_number, "pairs": pairs, "target": "main / alpha",
            "build": identity, "workloads": results}


def _run(output, package_root, workers, pairs):
    with output.open("x", encoding="utf-8") as destination:
        for worker in range(workers):
            result = subprocess.run(
                [sys.executable, "-I", "-B", str(Path(__file__).resolve()), "worker",
                 str(worker), str(pairs), str(package_root)],
                capture_output=True, text=True, timeout=300,
            )
            if result.returncode:
                raise RuntimeError(f"worker {worker} failed\n{result.stdout}{result.stderr}")
            row = json.loads(result.stdout)
            destination.write(json.dumps(row) + "\n")
            destination.flush()
            print(f"Completed worker {worker + 1}/{workers}", file=sys.stderr)
    _summarize(output)


def _summarize(path):
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
    assert rows, "no worker records"
    assert [row["worker"] for row in rows] == list(range(len(rows)))
    first = rows[0]
    assert all(row["build"] == first["build"] and row["pairs"] == first["pairs"] for row in rows)
    print(f'{first["target"]} | {len(rows)} workers, {first["pairs"]} alternating pairs each')
    print(json.dumps(first["build"], indent=2))
    for name, reference in first["workloads"].items():
        records = [row["workloads"][name] for row in rows]
        for record in records:
            assert record["model_calls"] == reference["model_calls"]
            assert all(len(times) == first["pairs"] for times in record["ms"].values())
        baseline = [median(record["ms"]["baseline"]) for record in records]
        scoped = [median(record["ms"]["scope"]) for record in records]
        reductions = [100 * (1 - new / old) for old, new in zip(baseline, scoped, strict=True)]
        speedups = [old / new for old, new in zip(baseline, scoped, strict=True)]
        rng = random.Random(73)
        bootstrap = sorted(
            median(rng.choices(reductions, k=len(reductions))) for _ in range(20_000)
        )
        fetch_ranges = {}
        for arm in ("baseline", "scope"):
            deltas = [delta for record in records for delta in record["fetch_deltas"][arm]]
            fetch_ranges[arm] = min(deltas), max(deltas)
        print(
            f"{name}: baseline {median(baseline):.3f} ms, scope {median(scoped):.3f} ms, "
            f"median paired reduction {median(reductions):.2f}%, "
            f"descriptive 95% bootstrap interval {bootstrap[499]:.2f}% to "
            f"{bootstrap[19499]:.2f}%, median throughput ratio {median(speedups):.2f}x"
        )
        print("  timed fetch deltas (min, max):", fetch_ranges)
        for arm, calls in reference["model_calls"].items():
            print(f"  {arm} native model calls:", calls)


def _positive(text):
    number = int(text)
    if number < 1:
        raise argparse.ArgumentTypeError("expected a positive integer")
    return number


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    run = commands.add_parser("run")
    run.add_argument("--package-root", type=Path, required=True)
    run.add_argument("--output", type=Path, required=True)
    run.add_argument("--workers", type=_positive, default=12)
    run.add_argument("--pairs", type=_positive, default=9)
    summarize = commands.add_parser("summarize")
    summarize.add_argument("path", type=Path)
    worker = commands.add_parser("worker")
    worker.add_argument("number", type=int)
    worker.add_argument("pairs", type=_positive)
    worker.add_argument("package_root", type=Path)
    args = parser.parse_args()
    if args.command == "run":
        _run(args.output.resolve(), args.package_root.resolve(), args.workers, args.pairs)
    elif args.command == "summarize":
        _summarize(args.path)
    else:
        print(json.dumps(_worker(args.number, args.pairs, args.package_root.resolve())))


if __name__ == "__main__":
    main()

