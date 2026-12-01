"""Safety P2-1: a lifecycle rejection at scope entry must leave the error to the ordinary read.

Compare each failing read in three arms: ordinary (no scope or hooks),
the original `fixed_probe.batch` scope, and the corrected `admission.batch`
scope. Both scoped arms install the same `fixed_probe.patched` read hooks.
Then rerun the recorded semantic and reference traces with the corrected
scope. Run from the probe folder, as for qualify.py.
"""
from contextlib import nullcontext, redirect_stdout
import hashlib
import io
import json
import os
from pathlib import Path
import runpy
from tempfile import TemporaryDirectory

from gyldan import ObjectHandle, instance_id, query
from gyldan_shared import Catalog, _native
import admission
import fixed_probe
from fixed_probe import patched
import qualify

root = Path(__file__).resolve().parent


class Sample:
    number: int
    text: str


def warmed(folder):
    """Return a session and a warm fixed reader with one row, read twice."""
    db = Catalog(folder).create("lifecycle")
    live = ObjectHandle(db.get_handle("main"))
    with live.transaction():
        concept = live.define(Sample)
    with live.transaction():
        identity = instance_id(live.create(concept, number=7, text="before"))
    reader = ObjectHandle(live._backend.snapshot(committed=True))
    row = reader.get(identity)
    selection = query(reader.get_class("Sample"))
    for _ in range(2):
        assert (row.number, row.text) == (7, "before")
        assert [(r.number, r.text) for r in selection] == [(7, "before")]
    return db, reader, row, identity, selection


def operations(reader, row, identity, selection):
    return {
        "unknown attribute": lambda: row.absent,
        "known field": lambda: row.number,
        "point get": lambda: reader.get(identity),
        "typed scan": lambda: list(selection),
    }


def close(db):
    db.close()


def fork(db):
    # Windows has no fork. Simulate an inherited session the way the session
    # guard detects one: by its recorded process ID.
    db._pid = -1


def restore(db):
    db._pid = os.getpid()
    if not db.is_closed():
        db.close()


ARMS = {
    "ordinary": lambda reader: nullcontext(),
    "original scope": lambda reader: fixed_probe.batch(reader),
    "corrected scope": lambda reader: admission.batch(reader),
}
CASES = {
    # lifecycle event before scope entry, lifecycle event inside the scope
    "closed before entry": (close, None),
    "closed inside scope": (None, close),
    "forked before entry (simulated)": (fork, None),
}


def outcome(folder, arm, case, name):
    before, inside = CASES[case]
    with patched(arm != "ordinary"):
        db, reader, row, identity, selection = warmed(folder)
        read = operations(reader, row, identity, selection)[name]
        stage, admitted = "entry", None
        try:
            if before:
                before(db)
            with ARMS[arm](reader) as proof:
                stage, admitted = "operation", proof is not None
                if inside:
                    inside(db)
                read()
        except Exception as error:
            return dict(stage=stage, error=type(error).__name__,
                        reason=getattr(error, "reason", None), admitted=admitted)
        finally:
            restore(db)
    raise AssertionError(f"{case} / {name} / {arm}: expected the read to fail")


def close_after_guard(folder, arm):
    """Simulate a close that completes after the session guard and before the native call."""
    with patched(True):
        db, reader, _, _, _ = warmed(folder)
        db.close()
        db._check = lambda: None
        try:
            with ARMS[arm](reader) as proof:
                pass
        except Exception as error:
            return dict(error=type(error).__name__, reason=getattr(error, "reason", None))
        finally:
            del db._check
            restore(db)
    return dict(declined=proof is None)


def recorded(name):
    return json.loads((root / name).read_text(encoding="utf-8"))


def corrected_regressions(temp):
    """Rerun the recorded semantic and reference traces with the corrected scope."""
    qualify.batch = admission.batch
    traces = {}
    for arm, enabled in (("baseline", False), ("corrected", True)):
        trace = qualify.semantics(temp / f"semantics-{arm}", enabled)
        trace["external publication"] = qualify.external_publication(temp / f"external-{arm}", enabled)
        traces[arm] = json.loads(json.dumps(trace))
    original_batch = fixed_probe.batch
    fixed_probe.batch = admission.batch
    try:
        printed = io.StringIO()
        with redirect_stdout(printed):
            runpy.run_path(str(root / "reference_laziness.py"), run_name="reference_laziness")
        references = json.loads(printed.getvalue())
    finally:
        fixed_probe.batch = original_batch
    assert traces["baseline"] == traces["corrected"] == recorded("semantic-results.json")
    assert references == recorded("reference-results.json")
    return {
        "semantic traces equal semantic-results.json in both arms": True,
        "reference traces equal reference-results.json": True,
        "reference probe scalar native reading calls": references["probe"]["scalar native reading calls"],
        "reference probe objects wrapped after following references":
            references["probe"]["objects wrapped after following references"],
    }


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    assert Path(_native.__file__).resolve().is_relative_to(root / "package")
    results = {
        "extension sha256": digest(_native.__file__),
        "fixed_probe.py sha256": digest(root / "fixed_probe.py"),
        "admission.py sha256": digest(root / "admission.py"),
        "cases": {},
    }
    with TemporaryDirectory(prefix="gyldan-lifecycle-") as temp:
        temp = Path(temp)
        count = 0
        for case in CASES:
            rows = results["cases"][case] = {}
            for name in ("unknown attribute", "known field", "point get", "typed scan"):
                rows[name] = {}
                for arm in ARMS:
                    count += 1
                    rows[name][arm] = outcome(temp / f"case-{count}", arm, case, name)
        results["close completing after the session guard (simulated)"] = {
            arm: close_after_guard(temp / f"race-{arm}", arm)
            for arm in ("original scope", "corrected scope")
        }
        results["corrected scope regressions"] = corrected_regressions(temp)

    def key(row):
        return row["stage"], row["error"], row["reason"]

    closed = results["cases"]["closed before entry"]
    # Reproduction against the original scope, as reported.
    assert key(closed["unknown attribute"]["ordinary"]) == ("operation", "AttributeError", None)
    assert key(closed["known field"]["ordinary"]) == ("operation", "NotAllowed", "storage_closed")
    assert key(closed["unknown attribute"]["original scope"]) == ("entry", "NotAllowed", "storage_closed")
    assert key(closed["known field"]["original scope"]) == ("entry", "NotAllowed", "storage_closed")
    # After the correction, every read fails as the ordinary path does.
    for case, rows in results["cases"].items():
        for name, arms in rows.items():
            assert key(arms["corrected scope"]) == key(arms["ordinary"]), (case, name)
            expected = case == "closed inside scope"
            assert arms["corrected scope"]["admitted"] is expected, (case, name)
    race = results["close completing after the session guard (simulated)"]
    assert race["original scope"] == dict(error="NotAllowed", reason="closed_handle")
    assert race["corrected scope"] == dict(declined=True)
    def differing(arm, part):
        return sorted(f"{case} / {name}" for case, rows in results["cases"].items()
                      for name, arms in rows.items()
                      if part(key(arms[arm])) != part(key(arms["ordinary"])))

    error, stage = (lambda row: row[1:]), (lambda row: row[0])
    results["summary"] = {
        "original scope: different error from ordinary": differing("original scope", error),
        "original scope: raised at entry instead of by the operation": differing("original scope", stage),
        "corrected scope: different error from ordinary": differing("corrected scope", error),
        "corrected scope: raised at entry instead of by the operation": differing("corrected scope", stage),
    }
    assert results["summary"]["original scope: different error from ordinary"] == [
        "closed before entry / unknown attribute"]
    assert not results["summary"]["corrected scope: different error from ordinary"]
    assert not results["summary"]["corrected scope: raised at entry instead of by the operation"]
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
