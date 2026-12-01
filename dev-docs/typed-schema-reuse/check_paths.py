"""Untimed diagnostics for the design B scratch probe. See the proposal for input revisions."""
import random
import sys
from collections import Counter
from contextlib import ExitStack
from pathlib import Path
from tempfile import TemporaryDirectory

import provider_probe
from gyldan_testing import MemoryStorage
from probe import BenchRecord, Catalog, ObjectHandle, instance_id, query


def check_rollback(candidate, provider):
    with TemporaryDirectory() as temp, ExitStack() as sessions:
        if provider == "Shared Py":
            db = sessions.enter_context(Catalog(Path(temp) / "catalog").create("example"))
        else:
            db = MemoryStorage()
        owner = ObjectHandle(db.get_handle("main"))
        with owner.transaction():
            schema = owner.define(BenchRecord)
        with owner.transaction():
            identity = instance_id(owner.create(schema, number=7, text="seven"))

        def observed():
            obj = owner.get(identity)
            return obj.number, obj.text

        assert observed() == (7, "seven")
        assert observed() == (7, "seven")
        memo = getattr(owner, "_proposal_last_schema", None)
        assert (memo is not None) == (candidate and provider == "Shared Py")

        class Cancel(Exception):
            pass

        try:
            with owner.transaction():
                owner.get(identity).number = 8
                assert observed() == (8, "seven")
                raise Cancel
        except Cancel:
            pass
        assert observed() == (7, "seven")
        print(f"candidate={candidate} {provider}: primed entry={memo is not None}, rollback 7/8/7 passed")


def count_calls(operation, expected):
    names = ("_descriptors", "_hierarchy_key", "property_facts")
    calls = Counter()

    def track(frame, event, arg):
        if event == "call" and frame.f_code.co_name in names:
            calls[frame.f_code.co_name] += 1

    assert operation() == expected
    sys.setprofile(track)
    try:
        actual = operation()
    finally:
        sys.setprofile(None)
    assert actual == expected
    return {name: calls[name] for name in names}


def check_profile():
    rows = [(index + 1000, f"record-{index:08d}") for index in range(1000)]
    order = random.Random(49).sample(range(len(rows)), len(rows))
    with TemporaryDirectory() as temp:
        catalog = Catalog(Path(temp) / "catalog")
        with catalog.create("example") as db:
            owner = ObjectHandle(db.get_handle("main"))
            with owner.transaction():
                schema = owner.define(BenchRecord)
            with owner.transaction():
                ids = [instance_id(owner.create(schema, number=n, text=s)) for n, s in rows]
        shuffled = [ids[index] for index in order]
        for candidate in (False, True):
            provider_probe.install(candidate)
            with catalog.open(name="example", read_only=True) as db:
                owner = ObjectHandle(db.get_handle("main"))
                selection = query(owner.get_class("BenchRecord"))
                operations = (
                    ("point", lambda: [(r.number, r.text) for r in map(owner.get, shuffled)],
                     [rows[index] for index in order]),
                    ("scan", lambda: [(r.number, r.text) for r in selection], rows),
                )
                for name, operation, expected in operations:
                    print(f"candidate={candidate} {name}: {count_calls(operation, expected)}")


if __name__ == "__main__":
    check_profile()
    for arm in (False, True):
        provider_probe.install(arm)
        for provider in ("Shared Py", "reference"):
            check_rollback(arm, provider)
