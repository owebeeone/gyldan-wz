"""Compare public typed reads with and without the fixed-view optimization."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import random
from statistics import median
import subprocess
from tempfile import TemporaryDirectory
from time import perf_counter_ns
import sys

from gyldan import ObjectHandle, instance_id, query
from gyldan_core import PropertyType as T, PropertyValue as V
from gyldan_shared import Catalog, _native
from fixed_probe import batch, patched


class Sample:
    number: int
    text: str


def seed(db, values):
    live = ObjectHandle(db.get_handle("main"))
    with live.transaction():
        concept = live.define(Sample)
    with live.transaction():
        ids = [instance_id(live.create(concept, number=n, text=s)) for n,s in values]
    return live, instance_id(concept), ids


def fixed(live, committed=True):
    return ObjectHandle(live._backend.snapshot(committed=committed))


def capture_error(fn):
    try:
        fn()
    except Exception as error:
        return type(error).__name__, getattr(error, "reason", None)
    raise AssertionError("expected operation to fail")


def values(owner, identity):
    row = owner.get(identity)
    return row.number, row.text


def semantics(root, enabled):
    cat = Catalog(root)
    with patched(enabled):
        with cat.create("checks") as db:
            live, concept, (identity,) = seed(db, [(7,"before")])
            prior = fixed(live)
            old_row = prior.get(identity)
            assert values(prior, identity) == (7,"before")
            trace = {}
            with batch(prior, enabled) as proof:
                assert (proof is not None) == enabled
                writer = ObjectHandle(db.get_handle("main"))
                writer._backend.start_transaction()
                try:
                    writer._backend.get_instance(identity).set_property("number", V(8,T.BIGINT))
                    dirty = fixed(writer, committed=False)
                    with batch(live, enabled) as live_proof:
                        assert live_proof is None
                        trace["staged live"] = values(live, identity)
                        assert trace["staged live"] == (8,"before")
                    with batch(dirty, enabled) as dirty_proof:
                        assert dirty_proof is None
                        trace["fixed pending"] = values(dirty, identity)
                        assert trace["fixed pending"] == (8,"before")
                    assert values(prior, identity) == (7,"before")
                finally:
                    writer._backend.rollback()
                assert values(live, identity) == (7,"before")
                trace["pending retained after rollback"] = values(dirty, identity)
                assert trace["pending retained after rollback"] == (8,"before")

                live_row = live.get(identity)
                first_field = live_row.number
                with writer.transaction():
                    changed = writer.get(identity)
                    changed.number = 9
                    changed.text = "after"
                trace["live interleaved commit"] = (first_field, live_row.text)
                assert trace["live interleaved commit"] == (7,"after")
                assert (old_row.number,old_row.text) == (7,"before")
                assert prior.get(identity) is old_row
                assert list(query(prior.get_class("Sample")))[0] is old_row

                with writer._backend.transaction():
                    writer._backend.get_instance(concept).define_property("later", T.STRING, False, V("default",T.STRING))
                assert capture_error(lambda: old_row.later)[0] == "AttributeError"
                latest = fixed(live)
                with batch(latest,enabled) as new_proof:
                    assert (new_proof is not None) == enabled
                    if enabled:
                        assert proof.token != new_proof.token
                    new = latest.get(identity)
                    # Simulate a stale cache entry carried forward to the same
                    # ID and selector in a newly published view.
                    old_reading = old_row._state.cache["number"]
                    new._state.cache["number"] = old_reading
                    trace["stale cache entry"] = new.number
                    assert trace["stale cache entry"] == 9
                    assert new._state.cache["number"] is not old_reading
                    trace["next fixed after schema commit"] = new.number,new.text,new.later,new.later
                    assert trace["next fixed after schema commit"] == (9,"after","default","default")
                assert (old_row.number,old_row.text) == (7,"before")
                trace["unknown identity"] = capture_error(lambda: prior.get("2f90cd73-fc77-4d53-9d1c-e13db4659b9f"))
                trace["fixed writes"] = capture_error(lambda: setattr(old_row,"number",10))

            with writer.transaction():
                holder = writer.create("concept", name="Holder")
                holder.properties["target"] = writer.create("property", name="target",
                    property_type="concept_instance", required=False, target_concept=writer.get_concept("Sample"))
                holder.properties["scores"] = writer.create("property", name="scores",
                    property_type="number", required=False, shape="list", element_type="number")
            with writer.transaction():
                holder_id = instance_id(writer.create("Holder", target=writer.get(identity), scores=[2, 4]))
            with writer.transaction():
                missing_id = instance_id(writer.create("Sample"))
            mixed = fixed(live)
            with batch(mixed, enabled) as mixed_proof:
                assert (mixed_proof is not None) == enabled
                holder_row = mixed.get(holder_id)
                target = holder_row.target
                assert holder_row.target is target
                trace["references and collections"] = target.number,list(holder_row.scores),list(holder_row.scores)
                trace["missing scalar"] = values(mixed, missing_id),values(mixed, missing_id)
                assert trace["references and collections"] == (9,[2,4],[2,4])
                assert trace["missing scalar"] == ((None,None),(None,None))

            with writer.transaction():
                writer._backend.install_migrations()
            migrations = fixed(live)
            with batch(migrations, enabled) as migration_proof:
                assert migration_proof is None
                trace["migration vocabulary fallback"] = values(migrations, identity)
                assert trace["migration vocabulary fallback"] == (9,"after")

            with batch(prior, enabled) as close_proof:
                assert (close_proof is not None) == enabled
                assert old_row.number == 7
                db.close()
                trace["close within batch"] = capture_error(lambda: old_row.number)
                assert trace["close within batch"] == ("NotAllowed","storage_closed")
            return trace


def external_publication(root, enabled):
    cat = Catalog(root)
    with cat.create("remote") as db:
        _, _, (identity,) = seed(db, [(7, "before")])
    with cat.open(name="remote", read_only=True) as db, patched(enabled):
        live = ObjectHandle(db.get_handle("main"))
        prior = fixed(live)
        assert values(prior, identity) == (7, "before")
        assert values(live, identity) == (7, "before")
        with batch(prior, enabled) as proof:
            assert (proof is not None) == enabled
            subprocess.run([sys.executable, "-B", __file__, "writer", str(root), identity],
                           check=True, timeout=30)
            old = values(prior, identity)
            current = values(live, identity)
            newer = fixed(live)
            with batch(newer, enabled) as new_proof:
                if enabled:
                    assert new_proof is not None and new_proof.token != proof.token
                fresh = values(newer, identity)
            assert (old, current, fresh) == ((7, "before"), (10, "remote"), (10, "remote"))
            return old, current, fresh


def write_remote(root, identity):
    with Catalog(root).open(name="remote") as db:
        owner = ObjectHandle(db.get_handle("main"))
        with owner.transaction():
            row = owner.get(identity)
            row.number = 10
            row.text = "remote"


def worker(seed_id):
    rows = [(1000+i,f"record-{i:08d}") for i in range(1000)]
    order = random.Random(49).sample(range(1000),1000)
    with TemporaryDirectory(prefix="gyldan-fixed-worker-") as temp:
        cat = Catalog(Path(temp)/"catalog")
        with cat.create("time") as db:
            _, _, ids = seed(db, rows)
        with cat.open(name="time",read_only=True) as db:
            owner = ObjectHandle(db.get_handle("main").snapshot(committed=True))
            selection = query(owner.get_class("Sample"))
            shuffled=[ids[i] for i in order]
            ops = {"point": (lambda: [(r.number,r.text) for r in map(owner.get,shuffled)], [rows[i] for i in order]),
                   "scan": (lambda: [(r.number,r.text) for r in selection], rows)}
            for fn, expected in ops.values():
                assert fn() == expected
            samples = {state: {op: [] for op in ops} for state in ("baseline","probe")}
            before = db.read_index_statistics()
            assert before["built"] and before["enabled"]
            for repeat in range(9):
                ordering = (True,False) if (seed_id+repeat) % 2 else (False,True)
                for enabled in ordering:
                    with patched(enabled):
                        for op,(fn,expected) in ops.items():
                            start = perf_counter_ns()
                            with batch(owner, enabled) as proof:
                                assert (proof is not None) == enabled
                                actual = fn()
                            elapsed = (perf_counter_ns()-start)/1e6
                            assert actual == expected
                            samples["probe" if enabled else "baseline"][op].append(elapsed)
            after = db.read_index_statistics()
            assert after["fetches"] == before["fetches"]
            calls={}
            backend = owner._backend
            native = backend._core
            for enabled in (False,True):
                label="probe" if enabled else "baseline"
                calls[label]={}
                for op,(fn,expected) in ops.items():
                    counted=Counter()
                    def track(name,*args):
                        counted[name]+=1
                        return native(name,*args)
                    backend._core=track
                    try:
                        with patched(enabled),batch(owner,enabled):
                            assert fn()==expected
                    finally:
                        del backend._core
                    calls[label][op] = dict(counted)
            return dict(worker=seed_id,ms=samples,calls=calls,
                        binary_sha=hashlib.sha256(Path(_native.__file__).read_bytes()).hexdigest(),
                        fetch_delta=after["fetches"]-before["fetches"])


if __name__=="__main__":
    root=Path(__file__).parent
    assert Path(_native.__file__).resolve().is_relative_to(root/"package")
    if sys.argv[1]=="semantics":
        with TemporaryDirectory(prefix="gyldan-fixed-checks-") as temp:
            original=semantics(Path(temp)/"baseline",False)
            candidate=semantics(Path(temp)/"probe",True)
            original["external publication"] = external_publication(Path(temp)/"external-base",False)
            candidate["external publication"] = external_publication(Path(temp)/"external-probe",True)
            assert original==candidate
            print(json.dumps(candidate,indent=2))
    elif sys.argv[1]=="writer":
        write_remote(Path(sys.argv[2]), sys.argv[3])
    else:
        print(json.dumps(worker(int(sys.argv[1]))))
