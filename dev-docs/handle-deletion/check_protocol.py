"""Bounded design experiment. Run with Python 3, no Gyldan installation required."""
from collections import deque
from typing import NamedTuple


class State(NamedTuple):
    # One possible new incoming dependency from a surviving publisher.
    intent: str = "none"
    writer: bool = False
    journal: str = "absent"
    visible_edge: bool = False
    marked: bool = False
    wrapper: bool = True
    mapping: bool = True
    exclusive: bool = False


def successors(s, fault):
    if s.intent == "none" and not s.marked:
        yield "register", s._replace(intent="pending", writer=True)
    if s.writer:
        yield "publisher dies", s._replace(writer=False)
        if s.journal == "absent":
            yield "append", s._replace(journal="readable")
    if s.journal == "readable":
        yield "protect", s._replace(journal="protected")
        yield "lose unsynced tail", s._replace(journal="absent", writer=False)
    if s.intent == "pending":
        if s.journal == "absent" and (not s.writer or fault == "late writer"):
            yield "clear absent", s._replace(intent="aborted")
        if s.journal == "readable" and fault == "ignore tail" and not s.writer:
            yield "discard evidence", s._replace(intent="aborted")
        if s.journal == "protected":
            yield "resolve", s._replace(intent="committed", writer=False,
                                        visible_edge=fault != "stale index")
    if s.intent == "committed" and not s.visible_edge:
        yield "refresh", s._replace(visible_edge=True)
    if not s.marked and not s.visible_edge and s.intent != "pending":
        yield "retire", s._replace(marked=True)
    if s.wrapper:
        yield "close wrapper", s._replace(wrapper=False)
    elif s.mapping:
        yield "release final mapping", s._replace(mapping=False)
    if s.marked and not s.exclusive and not s.wrapper:
        if not s.mapping or fault == "early release":
            yield "take exclusive", s._replace(exclusive=True)


def explore(fault=None):
    queue = deque([(State(), ())])
    seen = set()
    while queue:
        state, trace = queue.popleft()
        if state in seen:
            continue
        seen.add(state)
        if state.marked and state.journal == "protected":
            return trace
        if state.exclusive and state.mapping:
            return trace
        for action, following in successors(state, fault):
            queue.append((following, trace + (action,)))
    if not any(s.exclusive for s in seen) or not any(s.visible_edge for s in seen):
        raise RuntimeError("Missing successful retirement or publication")
    print(len(seen), "reachable states, no violation")
    return ()


if __name__ == "__main__":
    if explore():
        raise RuntimeError("Unexpected safety violation")
    for fault in ("late writer", "ignore tail", "stale index", "early release"):
        witness = explore(fault)
        if not witness:
            raise RuntimeError(f"Missing counterexample for {fault}")
        print(fault, " > ".join(witness))
