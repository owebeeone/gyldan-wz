"""Corrected scope entry for the scratch probe (remediation of Safety P2-1).

`fixed_probe.batch` let a closed or inherited session raise at scope entry,
before the requested read ran. Here an expected lifecycle rejection declines
the optimization instead: the scope yields no proof, reads stay ordinary, and
the ordinary operation decides the error. The read hooks are unchanged and
still come from `fixed_probe.patched`. The recorded timings used
`fixed_probe.batch`; every timed candidate pass was admitted, so none of them
reached this changed branch.
"""
from contextlib import contextmanager

from gyldan_core import NotAllowed
from gyldan_core.migrations import in_migration_callback
from gyldan_shared.core_provider import CoreHandle
from fixed_probe import ReadView, _active_view

# Rejections raised by the existing lifecycle guards for a closed or inherited
# session. The session guard raises the first two. The native call raises
# `closed_handle` when a close completes after that guard has passed.
LIFECYCLE_REJECTIONS = frozenset(("storage_closed", "forked", "closed_handle"))
# The receiver can never qualify. These are the two declines `fixed_probe.batch` already made.
INELIGIBLE = frozenset(("committed_read_requires_serialization",))
NOT_FIXED_COMMITTED = "committed read requires a fixed committed handle"


def admit(owner):
    """Return a proof for this scope, or None when the optimization declines."""
    if not (owner._fixed and type(owner._backend) is CoreHandle and not in_migration_callback()):
        return None
    try:
        token = owner._backend._core("scratch_fixed_read_token")
    except NotAllowed as error:
        if error.reason in INELIGIBLE or error.reason in LIFECYCLE_REJECTIONS:
            return None
        raise
    except ValueError as error:
        if str(error) != NOT_FIXED_COMMITTED:
            raise
        return None
    return ReadView(owner, token)


@contextmanager
def batch(owner, enabled=True):
    proof = admit(owner) if enabled else None
    reset = _active_view.set(proof)
    try:
        yield proof
    finally:
        _active_view.reset(reset)
