"""Scratch fast path for typed reads already owned by a fixed committed snapshot."""
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass

from gyldan import objects
from gyldan_core import NotAllowed
from gyldan_core.migrations import in_migration_callback
from gyldan_shared.core_provider import CoreHandle, _NativePropertyReading


@dataclass(frozen=True, slots=True)
class ReadView:
    owner: objects.ObjectHandle
    token: tuple


_active_view = ContextVar("fixed_read_probe", default=None)
_original_reading = objects._State._reading
_original_sync = objects.ObjectHandle._sync_transaction


def sync_transaction(owner):
    view = _active_view.get()
    if (view is not None and view.owner is owner and owner._transaction is None
            and not owner._stale and not in_migration_callback()):
        # Preserve immediate session close and cross-process checks. A fixed
        # CoreHandle has no writer transaction to synchronize.
        owner._backend._database._check()
        return None
    return _original_sync(owner)


def read_property(state, prop):
    view = _active_view.get()
    if (view is not None and view.owner is state.owner and not state.invalid
            and not state.committed and prop.shape == "scalar"
            and not state.migration_aware and not in_migration_callback()):
        cached = state.cache.get(prop.storage_name)
        if (type(cached) is _NativePropertyReading and cached.instance_id == state.identity
                and cached.property_name == prop.storage_name and cached.key.value is None
                and cached.entries is None and cached.entry_order == "canonical"
                and cached._cache_token == view.token):
            # The token, pinned view, owner and selector certify this immutable
            # reading. Keep the same liveness/fork check as the regular provider.
            state.owner._backend._database._check()
            return cached
    return _original_reading(state, prop)


@contextmanager
def patched(enabled=True):
    if enabled:
        objects._State._reading = read_property
        objects.ObjectHandle._sync_transaction = sync_transaction
    try:
        yield
    finally:
        if enabled:
            objects._State._reading = _original_reading
            objects.ObjectHandle._sync_transaction = _original_sync


@contextmanager
def batch(owner, enabled=True):
    proof = None
    if (enabled and owner._fixed and type(owner._backend) is CoreHandle
            and not in_migration_callback()):
        try:
            token = owner._backend._core("scratch_fixed_read_token")
        except NotAllowed as error:
            if error.reason != "committed_read_requires_serialization":
                raise
        except ValueError as error:
            if str(error) != "committed read requires a fixed committed handle":
                raise
        else:
            proof = ReadView(owner, token)
    reset = _active_view.set(proof)
    try:
        yield proof
    finally:
        _active_view.reset(reset)
