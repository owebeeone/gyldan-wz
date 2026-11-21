#pragma once
// Scratch-only instrumentation for the writer-mutation-amplification quantification.
// Included by the overlay copies of bplus_tree.h, binding.h, radix_map.h, table_store.h
// and allocation.h. The workspace headers are never modified.
#include <chrono>
#include <cstddef>
#include <cstdint>
#include <vector>

namespace qwm {
// family: 0 = B+ slot directory (RadixMap over TableStore, Value = fixed_ref<byte>)
//         1 = object table (RadixMap over GenerationStore)
//         2 = other TableStore radix maps (grow-list slots)
struct Counters {
    std::uint64_t find[3]{};        // RadixMap::find calls
    std::uint64_t open[3]{};        // RadixMap::open<> node opens (validated read_bytes)
    std::uint64_t mirror_load[3]{}; // Batch::branch child loads (eager 64 or lazy 1)
    std::uint64_t copy_branch[3]{}; // published branches copied by writable()
    std::uint64_t copy_leaf[3]{};   // published leaves copied by writable()
    std::uint64_t copy_field_ops[3]{}; // validated load+store pairs done by writable() copies
    std::uint64_t batches[3]{};     // Batch constructions
    std::uint64_t mut_get_dir = 0;  // Mutation::get that went to Directory::find
    std::uint64_t mut_get_pending = 0; // Mutation::get answered from pending_
    std::uint64_t mut_set = 0;      // Mutation::set calls (each = one batch.set)
    std::uint64_t ctx_get = 0;      // Reader/Writer::View get (read paths)
    std::uint64_t bpt_image = 0;    // BPlusTree::image calls
    std::uint64_t bpt_prepare = 0;  // prepare_with calls (insert or assign)
    std::uint64_t bpt_erase = 0;    // prepare_erase calls
    std::uint64_t bpt_compare_get = 0; // set_if_changed (get + compare) calls
    double bpt_ns = 0;              // wall time inside prepare_with / prepare_erase
    double tbl_ns = 0;              // wall time inside TableStore::create / write
    double alloc_ns = 0;            // wall time inside generations BumpAllocator::allocate
    std::uint64_t allocs = 0;       // generations allocations
    std::uint64_t alloc_bytes = 0;  // payload bytes requested
    std::uint64_t alloc_hash = 1469598103934665603ULL; // FNV-1a over the allocation sequence
};
inline Counters c;

struct Extent {
    const std::byte *p;
    std::size_t n;
};
inline std::vector<Extent> extents;
inline bool record_extents = true;

inline void mix(std::uint64_t v) noexcept {
    for (int i = 0; i < 8; ++i) {
        c.alloc_hash ^= (v >> (8 * i)) & 0xff;
        c.alloc_hash *= 1099511628211ULL;
    }
}

inline std::uint64_t content_hash() noexcept {
    std::uint64_t h = 1469598103934665603ULL;
    for (const auto &e : extents) {
        for (std::size_t i = 0; i < e.n; ++i) {
            h ^= static_cast<std::uint8_t>(e.p[i]);
            h *= 1099511628211ULL;
        }
    }
    return h;
}

struct Timer {
    double *sink;
    std::chrono::steady_clock::time_point start = std::chrono::steady_clock::now();
    explicit Timer(double &s) : sink(&s) {}
    ~Timer() {
        *sink += std::chrono::duration<double, std::nano>(std::chrono::steady_clock::now() - start)
                     .count();
    }
};
} // namespace qwm
