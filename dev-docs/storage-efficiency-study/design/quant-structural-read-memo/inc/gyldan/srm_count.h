#pragma once
// quant-structural-read-memo instrumentation and variant switches. Prototype
// only; compiled to nothing unless SRM_COUNT is defined. Not a proposed change.
#include <cstdint>
#ifndef SRM_LEAF
#define SRM_LEAF 0 // (directory root, slot>>6) -> validated const Leaf*
#endif
#ifndef SRM_NODE
#define SRM_NODE 0 // NodeRef -> (const Node*, occupancy)
#endif
#ifndef SRM_ROOT
#define SRM_ROOT 0 // per-View decoded Root, directory State, tree Roots
#endif
#ifndef SRM_WRITER
#define SRM_WRITER 0 // same caches in transaction contexts, epoch-invalidated
#endif
#ifndef SRM_LEAF_WAYS
#define SRM_LEAF_WAYS 256
#endif
#ifndef SRM_NODE_WAYS
#define SRM_NODE_WAYS 256
#endif
namespace srm {
enum Counter : int {
    dir_find,    // SlotBinding get() reaching the directory
    radix_find,  // full root-to-leaf RadixMap descents (find or find_leaf)
    radix_open,  // RadixMap::open (validated node admission)
    leaf_hit,    // leaf-span cache hits
    leaf_miss,   // leaf-span cache misses
    bpt_open,    // B+ node descriptor admissions (full path)
    node_hit,    // B+ descriptor memo hits
    occ_read,    // B+ count Box reads (full path)
    occ_hit,     // B+ occupancy memo hits
    key_read,    // key_bytes (key allocation read_bytes)
    root_decode, // View: Root read through object table
    root_hit,    // View: memoised Root reused
    count_
};
inline std::uint64_t counters[count_] = {};
inline const char *names[count_] = {"dir_find", "radix_find", "radix_open", "leaf_hit",
                                    "leaf_miss", "bpt_open", "node_hit", "occ_read",
                                    "occ_hit", "key_read", "root_decode", "root_hit"};
} // namespace srm
#ifdef SRM_COUNT
#define SRM_INC(c) (++::srm::counters[::srm::c])
#else
#define SRM_INC(c) ((void)0)
#endif
