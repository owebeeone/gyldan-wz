# Fixed-view row metadata reuse

Target `main`, GyldanDB alpha. This follows the [accepted fixed-view read implementation](FixedViewReadReuse-ImplementationVerdict.md). The Windows Release scratch experiment measured 79% less elapsed time for repeated point reads and 54% for scans of 1,000 warm two-field rows. The prototype's two optimizations address metadata work after the read index has already supplied the data.

## Point reads

Use the existing typed fixed-read scope. A successful ordinary point lookup in an admitted fixed view records the returned wrapper under its canonical UUID. Only another lookup of that exact string on the owning handle may return it directly, after the scope verifies that the session is still open. Do not use wrappers created through cursor or reference traversal as proof of a successful point lookup. Let misses, live or pending views, migration cases, and invalid scope contexts use the ordinary lookup. Preserve wrapper identity and the existing validation and error behavior on those paths.

## Scans

Use the same admission to request shared metadata when a typed query creates its native iterator. Keep the existing cursor advance and close checks. The native cursor retains the first captured metadata owner within its existing connection-managed payload. After Python converts and retains that capture, subsequent rows may omit the common bundle only if they carry that same native metadata object. Different captures carry full metadata. The row UUID, actual concept, schema availability and migration flag travel with every row.

Reuse the converted immutable query view, schema version and descriptors within that Python iterator. The cursor capture stays fixed after typed scope exit, while typed synchronization and field reads continue to follow the scope currently in effect. References keep their existing lazy traversal. This design adds no public entry point and changes no write operation or stored format.

## Qualification

Run the full typed and Shared Python suites on Windows x64 Release. Add focused coverage for point provenance and misses, mixed inherited scan ordering and metadata, cursor reuse and escape, live commit versus a fixed view, lazy references, and session closure. Compare the integrated candidate with the accepted fixed-view baseline on matched fixtures, use repeated paired warm runs, and report cold-point setup separately. Validate returned fields and order, bridge work counts, and read-index fetch deltas. Include LMDB under the same environment for the remaining gap. Time durable writes before and after with the same transaction sizes. Have independent Code and State reviewers inspect the settled implementation.
