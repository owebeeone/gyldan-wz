# UUID interning and object identity

Recorded at the user's request, 17 November 2026. **Future implementation note
only.** This does not expand the current B+ tree implementation scope or change
existing model/file-format requirements.

## Intended representation

Intern the UUID's canonical bytes and use that immutable UUID key to locate
the specific model object it identifies: a concept, property, field or another
applicable entity. The UUID directory maps that key to the appropriate object
reference/handle, retaining whatever entity-kind information lookup requires.

The target object's ordinary payload need not contain a second copy of its UUID
bytes merely to repeat the directory key. Its UUID identity is represented by
the canonical key and the association between that key and its target.

The UUID must remain recoverable when an operation needs it. Looking up an
object by UUID already supplies the key; returning key and value together can
preserve it for the caller. Access that begins only with an object reference
needs an explicit route back to its canonical UUID key, such as a retained key
reference in the object/handle or suitable reverse-directory metadata. A
forward UUID-to-object tree alone does not provide that reverse route. Select
that layout in the future design; the goal is to avoid duplicate UUID bytes,
not to discard the ability to retrieve the UUID.

## Relationship to key interning

The proposed [B+ tree key interning](../gyldan-bplus-tree/dev-docs/INTERNED_REFERENCE_KEYS.md)
can share the immutable UUID allocation. The UUID-to-object directory's value
is the model object reference, rather than another UUID copy. Where a distinct
canonical-key pool is used, its result supplies the key reference adopted by
the UUID directory. Whether these directories can be combined is future work;
this note does not require a particular tree count or entry layout.

Use bytewise comparisons and retain the full canonical UUID representation.
Pointer/reference encodings are storage locations, not replacements for UUID
identity across allocations, mappings or independently scoped databases.

The directories and their association with object creation/deletion must obey
the same transaction, publication, rollback and retained-snapshot rules as the
objects they identify. Do not free an interned UUID while a directory entry,
object handle or retained historical state can still reference it.

This note concerns model-object storage. It does not authorize removing UUIDs
required in file headers, journal/wire representations, or other independent
identity/relationship records. Those formats retain their owning requirements.
