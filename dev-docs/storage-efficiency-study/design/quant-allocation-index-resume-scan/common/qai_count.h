#pragma once
// Scratch-only instrumentation for the allocation-index-resume-scan quantification.
// Included only by the overlay copies of gyldan/generations/allocation_index.h.
// The workspace headers are never modified.
#include <chrono>
#include <cstdint>
#include <vector>

namespace qai {
struct Counters {
    std::uint64_t ctor = 0;            // AllocationIndex constructions (one per attached Segment)
    double ctor_ns = 0;                // time in the constructor (make_unique zeroing)
    std::uint64_t clear = 0;           // clear() calls
    std::uint64_t ext_insert = 0;      // insert() from register_allocation (writer's own allocations)
    std::uint64_t ext_stores = 0;      // entry stores done by those inserts
    std::uint64_t find = 0;            // find() calls
    std::uint64_t hit = 0;             // answered from entries_
    std::uint64_t oob = 0;             // offset >= capacity
    std::uint64_t miss = 0;            // went to the miss path
    std::uint64_t miss_sealed = 0;     // ... on a view marked sealed
    std::uint64_t miss_found = 0;      // miss path returned a header
    std::uint64_t miss_null = 0;       // miss path returned nullptr (scan)
    std::uint64_t early_null = 0;      // resume only: offset below scanned_ -> nullptr at once
    std::uint64_t headers = 0;         // allocation headers parsed by miss scans
    std::uint64_t reparsed = 0;        // ... of which were already indexed (entry already == header)
    std::uint64_t zero_words = 0;      // zero words stepped by miss scans
    std::uint64_t scan_stores = 0;     // entry stores done by miss scans
    std::uint64_t restores = 0;        // ... of which rewrote an entry that already held that header
    std::uint64_t scan_bytes = 0;      // bytes traversed by miss scans (stop cursor - start cursor)
    std::uint64_t skipped_bytes = 0;   // resume only: prefix bytes not re-traversed
    std::uint64_t lowered = 0;         // resume only: external insert below scanned_ lowered it
    double miss_ns = 0;                // wall time inside the miss path
};
inline Counters c;

// Optional miss-event trace (enabled by the bench for selected transactions).
struct Event {
    std::uint32_t segment;
    std::uint32_t sealed;
    std::uint64_t at;
    std::uint64_t start;   // cursor where the scan started
    std::uint64_t stop;    // cursor where the scan stopped
    std::uint64_t headers; // headers parsed by this miss
    std::uint32_t found;
    double ns;
    const void *index;
};
inline bool trace = false;
inline std::vector<Event> events;

inline double now_ns() noexcept {
    using namespace std::chrono;
    return double(duration_cast<nanoseconds>(steady_clock::now().time_since_epoch()).count());
}
} // namespace qai
