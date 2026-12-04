# Bytes values in GyldanDB

Target `main` for GyldanDB alpha.

`bytes` stores an immutable sequence of arbitrary bytes. Python gets and sets
ordinary `bytes`. Scalar properties, defaults, list entries, and map values can
use the type. An empty bytes value counts as present and remains distinct from
null and absence. Whole-value replacement follows the usual transaction,
snapshot, and merge semantics.

## Queries and validation

Equality compares the contents. Ordering is lexicographic over unsigned bytes,
with a matching shorter prefix first. This is the ordering for range predicates,
ascending and descending sort, and comparison of bytes-valued list entries.
Existing missing-value placement applies.

The field determines how `contains` matches.

| Field | Example | Match |
| --- | --- | --- |
| Text scalar | `files.title.contains("report")` | Case-sensitive text substring |
| Bytes scalar | `files.payload.contains(b"\x00\xff")` | Contiguous sequence of bytes |
| List or map | `files.chunks.contains(b"\x00\xff")` | A whole entry equal to the argument |

Text and bytes substrings require a needle of the same type. An empty needle
matches every present value of that type. A selected list or map entry takes
the scalar rules. Queries use the existing scan and comparison path.

`value.byte_length(min=..., max=...)` constrains the number of bytes, with
inclusive optional bounds. Regex for binary data, byte-valued map keys,
secondary indexes for bytes, and streaming large files are separate features.

## Storage and compatibility

Store raw bytes in a distinct derived value cell. Encode the journal value
with a distinct discriminator and a definite-length CBOR byte string.
Frame encoding 1 carries logical record encoding 3. CLI JSON uses a singleton
tag such as `{"$bytes":"AP8="}` with canonical padded base64.

The effective value size is limited by the segment allocation and journal
admission budgets. Reject oversize values before publication and test the
boundary through reopen and journal-only rebuild.

Normal open directs record formats 1 and 2 to the upgrade tool. Format 1
receives deterministic map positions and format 2 carries its existing map
order into format 3. The tool writes new journals to a separate catalog,
which ordinary recovery uses to build derived files. Exercise both paths
with earlier-format fixtures and verify identity, history, and map order.
