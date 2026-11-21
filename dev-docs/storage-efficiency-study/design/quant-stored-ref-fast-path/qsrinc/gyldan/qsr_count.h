#pragma once
// QSR overlay instrumentation (quant-stored-ref-fast-path). Compiled to nothing
// unless QSR_COUNT is defined. Not part of any proposed change.
#include <cstdint>
#ifndef QSR_A
#define QSR_A 0
#endif
#ifndef QSR_B
#define QSR_B 0
#endif
#ifndef QSR_C
#define QSR_C 0
#endif
namespace qsr {
enum Counter : int {
    view_calls,        // SegmentFiles::view (non-control)
    view_control,      // SegmentFiles::view (control segment)
    locate_calls,      // SegmentFiles::locate (registry lookups)
    allocation_at,     // Space::allocation_at / allocation_at_in
    holder_checks,     // GenerationStore::validate_holder (checked body)
    stored_loads,      // GenerationStore StoredFixedRef::load
    resolves,          // GenerationStore::resolve
    cache_hits,        // per-view segment-view cache hit
    cache_misses,      // per-view segment-view cache miss (fell back to view())
    count_
};
inline std::uint64_t counters[count_] = {};
inline const char *names[count_] = {"view",          "view_control", "locate",
                                    "allocation_at", "holder_checks", "stored_loads",
                                    "resolves",      "cache_hits",    "cache_misses"};
} // namespace qsr
#ifdef QSR_COUNT
#define QSR_INC(c) (++::qsr::counters[::qsr::c])
#else
#define QSR_INC(c) ((void)0)
#endif
