// Standalone micro-benchmark for candidate registry-lazy-commit.
// Mirrors gyldan-mapped/include/gyldan/mapped/address_table.h (flat 2^26-entry table,
// one entry per 4 MiB slice below 2^48) and compares it with:
//   L2 : proposal - committed 64 KiB top array of 8192 leaf pointers, 64 KiB leaves
//        (8192 entries, 32 GiB of VA each) committed on demand in install().
//   PG : single 512 MiB MEM_RESERVE, 4 KiB pages committed on demand in install(),
//        guarded by a committed 16 KiB bitmap (one bit per table page) read in find().
// Nothing here touches the GyldanDB workspace.
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <psapi.h>
#include <atomic>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <mutex>
#include <random>
#include <vector>

#pragma comment(lib, "psapi.lib")

static constexpr std::uint64_t slice_bytes = std::uint64_t{1} << 22;
static constexpr std::uint64_t address_end = std::uint64_t{1} << 48;
static constexpr std::uint64_t entries = address_end / slice_bytes; // 2^26

struct Reg {
    void *context;
    const void *binding;
    std::uint16_t number;
    std::byte *base;
    std::uint64_t capacity;
    std::atomic<std::uint64_t> end;
};

static double private_mib() {
    PROCESS_MEMORY_COUNTERS_EX pmc{};
    pmc.cb = sizeof(pmc);
    GetProcessMemoryInfo(GetCurrentProcess(), reinterpret_cast<PROCESS_MEMORY_COUNTERS *>(&pmc),
                         pmc.cb);
    return pmc.PrivateUsage / 1048576.0;
}
static double ws_mib() {
    PROCESS_MEMORY_COUNTERS_EX pmc{};
    pmc.cb = sizeof(pmc);
    GetProcessMemoryInfo(GetCurrentProcess(), reinterpret_cast<PROCESS_MEMORY_COUNTERS *>(&pmc),
                         pmc.cb);
    return pmc.WorkingSetSize / 1048576.0;
}

using clk = std::chrono::steady_clock;
static double us_since(clk::time_point t) {
    return std::chrono::duration<double, std::micro>(clk::now() - t).count();
}

// ---------------- flat (status quo) ----------------
struct Flat {
    std::atomic<std::uintptr_t *> table_{nullptr};
    std::mutex mutex_;
    double setup_us = 0;
    Reg *find(const void *address) const noexcept {
        const auto at = reinterpret_cast<std::uintptr_t>(address);
        auto *table = table_.load(std::memory_order_acquire);
        if (!table || at >= address_end) return nullptr;
        auto *found = reinterpret_cast<Reg *>(
            std::atomic_ref<std::uintptr_t>(table[at >> 22]).load(std::memory_order_acquire));
        if (!found || at - reinterpret_cast<std::uintptr_t>(found->base) >= found->capacity)
            return nullptr;
        return found;
    }
    void install(Reg &r) {
        std::lock_guard g(mutex_);
        if (!table_.load(std::memory_order_relaxed)) {
            auto t = clk::now();
            void *p = VirtualAlloc(nullptr, entries * 8, MEM_RESERVE | MEM_COMMIT, PAGE_READWRITE);
            setup_us = us_since(t);
            if (!p) { std::printf("flat VirtualAlloc failed %lu\n", GetLastError()); std::exit(1); }
            table_.store(static_cast<std::uintptr_t *>(p), std::memory_order_release);
        }
        auto *table = table_.load(std::memory_order_relaxed);
        const auto first = reinterpret_cast<std::uintptr_t>(r.base) >> 22;
        const auto count = (r.capacity + slice_bytes - 1) / slice_bytes;
        for (std::uint64_t i = 0; i < count; ++i)
            std::atomic_ref<std::uintptr_t>(table[first + i])
                .store(reinterpret_cast<std::uintptr_t>(&r), std::memory_order_release);
    }
};

// ---------------- two-level (proposal) ----------------
struct TwoLevel {
    static constexpr std::uint64_t leaf_entries = 8192;                  // 64 KiB leaf
    static constexpr std::uint64_t top_entries = entries / leaf_entries; // 8192 -> 64 KiB
    std::atomic<std::atomic<std::uintptr_t> **> top_{nullptr};
    std::mutex mutex_;
    double setup_us = 0, leaf_us = 0;
    int leaves = 0;
    Reg *find(const void *address) const noexcept {
        const auto at = reinterpret_cast<std::uintptr_t>(address);
        auto **top = top_.load(std::memory_order_acquire);
        if (!top || at >= address_end) return nullptr;
        const auto slice = at >> 22;
        auto *leaf = std::atomic_ref<std::atomic<std::uintptr_t> *>(top[slice >> 13])
                         .load(std::memory_order_acquire);
        if (!leaf) return nullptr;
        auto *found = reinterpret_cast<Reg *>(leaf[slice & (leaf_entries - 1)].load(std::memory_order_acquire));
        if (!found || at - reinterpret_cast<std::uintptr_t>(found->base) >= found->capacity)
            return nullptr;
        return found;
    }
    void install(Reg &r) {
        std::lock_guard g(mutex_);
        if (!top_.load(std::memory_order_relaxed)) {
            auto t = clk::now();
            void *p = VirtualAlloc(nullptr, top_entries * 8, MEM_RESERVE | MEM_COMMIT, PAGE_READWRITE);
            setup_us = us_since(t);
            top_.store(static_cast<std::atomic<std::uintptr_t> **>(p), std::memory_order_release);
        }
        auto **top = top_.load(std::memory_order_relaxed);
        const auto first = reinterpret_cast<std::uintptr_t>(r.base) >> 22;
        const auto count = (r.capacity + slice_bytes - 1) / slice_bytes;
        for (std::uint64_t i = 0; i < count; ++i) {
            const auto s = first + i;
            auto *leaf = std::atomic_ref<std::atomic<std::uintptr_t> *>(top[s >> 13]).load(std::memory_order_relaxed);
            if (!leaf) {
                auto t = clk::now();
                leaf = static_cast<std::atomic<std::uintptr_t> *>(
                    VirtualAlloc(nullptr, leaf_entries * 8, MEM_RESERVE | MEM_COMMIT, PAGE_READWRITE));
                leaf_us += us_since(t);
                ++leaves;
                std::atomic_ref<std::atomic<std::uintptr_t> *>(top[s >> 13]).store(leaf, std::memory_order_release);
            }
            leaf[s & (leaf_entries - 1)].store(reinterpret_cast<std::uintptr_t>(&r), std::memory_order_release);
        }
    }
};

// ---------------- reserve + page commit + bitmap ----------------
struct PageCommit {
    static constexpr std::uint64_t pages = entries * 8 / 4096; // 131072
    std::atomic<std::uintptr_t *> table_{nullptr};
    std::atomic<std::uint64_t> *bits_ = nullptr; // pages/64 words = 16 KiB
    std::mutex mutex_;
    double setup_us = 0, page_us = 0;
    int committed_pages = 0;
    Reg *find(const void *address) const noexcept {
        const auto at = reinterpret_cast<std::uintptr_t>(address);
        auto *table = table_.load(std::memory_order_acquire);
        if (!table || at >= address_end) return nullptr;
        const auto slice = at >> 22;
        const auto page = slice >> 9;
        if (!(bits_[page >> 6].load(std::memory_order_acquire) & (std::uint64_t{1} << (page & 63))))
            return nullptr;
        auto *found = reinterpret_cast<Reg *>(
            std::atomic_ref<std::uintptr_t>(table[slice]).load(std::memory_order_acquire));
        if (!found || at - reinterpret_cast<std::uintptr_t>(found->base) >= found->capacity)
            return nullptr;
        return found;
    }
    void install(Reg &r) {
        std::lock_guard g(mutex_);
        if (!table_.load(std::memory_order_relaxed)) {
            auto t = clk::now();
            void *p = VirtualAlloc(nullptr, entries * 8, MEM_RESERVE, PAGE_READWRITE);
            bits_ = static_cast<std::atomic<std::uint64_t> *>(
                VirtualAlloc(nullptr, pages / 8, MEM_RESERVE | MEM_COMMIT, PAGE_READWRITE));
            setup_us = us_since(t);
            table_.store(static_cast<std::uintptr_t *>(p), std::memory_order_release);
        }
        auto *table = table_.load(std::memory_order_relaxed);
        const auto first = reinterpret_cast<std::uintptr_t>(r.base) >> 22;
        const auto count = (r.capacity + slice_bytes - 1) / slice_bytes;
        for (std::uint64_t i = 0; i < count; ++i) {
            const auto s = first + i;
            const auto page = s >> 9;
            if (!(bits_[page >> 6].load(std::memory_order_relaxed) & (std::uint64_t{1} << (page & 63)))) {
                auto t = clk::now();
                if (!VirtualAlloc(reinterpret_cast<std::byte *>(table) + page * 4096, 4096, MEM_COMMIT, PAGE_READWRITE)) {
                    std::printf("page commit failed\n"); std::exit(1);
                }
                page_us += us_since(t);
                ++committed_pages;
                bits_[page >> 6].fetch_or(std::uint64_t{1} << (page & 63), std::memory_order_release);
            }
            std::atomic_ref<std::uintptr_t>(table[s]).store(reinterpret_cast<std::uintptr_t>(&r), std::memory_order_release);
        }
    }
};

template <class T> static double bench(const T &t, const std::vector<const void *> &probes, int reps,
                                      std::uintptr_t &sink) {
    auto start = clk::now();
    std::uintptr_t acc = 0;
    for (int r = 0; r < reps; ++r)
        for (auto *p : probes) acc += reinterpret_cast<std::uintptr_t>(t.find(p));
    sink += acc;
    return std::chrono::duration<double, std::nano>(clk::now() - start).count() / (double(reps) * probes.size());
}

template <class T> static double chain(const T &t, const std::vector<const void *> &probes, int reps,
                                      std::uintptr_t &sink) {
    // latency-bound: the next probe index depends on the previous find() result
    const std::size_t mask = probes.size() - 1;
    std::size_t idx = 0;
    auto start = clk::now();
    for (long long i = 0; i < (long long)reps * (long long)probes.size(); ++i) {
        auto r = reinterpret_cast<std::uintptr_t>(t.find(probes[idx]));
        idx = (idx + 1 + (r & 1)) & mask;
    }
    sink += idx;
    return std::chrono::duration<double, std::nano>(clk::now() - start).count() / (double(reps) * probes.size());
}

int main(int argc, char **argv) {
    const int nseg = argc > 1 ? std::atoi(argv[1]) : 16;
    // Realistic segment placement: OS-chosen, 4 MiB aligned, 4 MiB capacity reservations
    // (same constraint as Mapping::map with Alignment slice_bytes) plus one 64 KiB root.
    std::vector<std::byte *> bases;
    for (int i = 0; i < nseg; ++i) {
        auto *raw = static_cast<std::byte *>(VirtualAlloc(nullptr, 2 * slice_bytes, MEM_RESERVE, PAGE_NOACCESS));
        auto aligned = (reinterpret_cast<std::uintptr_t>(raw) + slice_bytes - 1) & ~(slice_bytes - 1);
        bases.push_back(reinterpret_cast<std::byte *>(aligned));
    }
    std::vector<Reg> regs(nseg);
    for (int i = 0; i < nseg; ++i) {
        regs[i].base = bases[i];
        regs[i].capacity = slice_bytes;
        regs[i].number = static_cast<std::uint16_t>(i + 1);
    }
    std::mt19937_64 rng(1);
    std::vector<const void *> probes_rand(1 << 20), probes_hot(1 << 20), probes_miss(1 << 20);
    for (auto &p : probes_rand) {
        auto &r = regs[rng() % nseg];
        p = r.base + (rng() % slice_bytes);
    }
    for (auto &p : probes_hot) p = regs[0].base + 4096 + (rng() % 65536); // one segment
    for (auto &p : probes_miss) p = reinterpret_cast<const void *>(rng() % (std::uint64_t{1} << 47));

    double p0 = private_mib(), w0 = ws_mib();
    Flat flat;
    for (auto &r : regs) flat.install(r);
    double p1 = private_mib(), w1 = ws_mib();
    TwoLevel two;
    for (auto &r : regs) two.install(r);
    double p2 = private_mib(), w2 = ws_mib();
    PageCommit pc;
    for (auto &r : regs) pc.install(r);
    double p3 = private_mib(), w3 = ws_mib();

    // correctness cross-check: identical answers on all probe sets
    std::size_t mismatches = 0;
    for (auto *set : {&probes_rand, &probes_hot, &probes_miss})
        for (auto *p : *set) {
            auto *a = flat.find(p);
            if (a != two.find(p) || a != pc.find(p)) ++mismatches;
        }

    std::printf("segments=%d\n", nseg);
    std::printf("base addresses: first=%p last=%p\n", (void *)bases.front(), (void *)bases.back());
    std::printf("flat  : setup VirtualAlloc(512MiB commit) %.1f us; private +%.2f MiB; ws +%.3f MiB\n",
                flat.setup_us, p1 - p0, w1 - w0);
    std::printf("L2    : setup %.1f us + %d leaves %.1f us; private +%.3f MiB; ws +%.3f MiB\n",
                two.setup_us, two.leaves, two.leaf_us, p2 - p1, w2 - w1);
    std::printf("PG    : setup %.1f us + %d pages %.1f us; private +%.3f MiB; ws +%.3f MiB\n",
                pc.setup_us, pc.committed_pages, pc.page_us, p3 - p2, w3 - w2);
    std::printf("mismatches=%zu\n", mismatches);
    std::uintptr_t sink = 0;
    const int reps = 50;
    for (int round = 0; round < 3; ++round) {
        std::printf("round %d ns/find  rand: flat %.3f L2 %.3f PG %.3f | hot: flat %.3f L2 %.3f PG %.3f | miss(any VA<2^47): flat %.3f L2 %.3f PG %.3f\n",
                    round, bench(flat, probes_rand, reps, sink), bench(two, probes_rand, reps, sink),
                    bench(pc, probes_rand, reps, sink), bench(flat, probes_hot, reps, sink),
                    bench(two, probes_hot, reps, sink), bench(pc, probes_hot, reps, sink),
                    bench(flat, probes_miss, 5, sink), bench(two, probes_miss, 5, sink),
                    bench(pc, probes_miss, 5, sink));
    }
    for (int round = 0; round < 3; ++round)
        std::printf("round %d ns/find dependent-chain  rand: flat %.3f L2 %.3f PG %.3f | hot: flat %.3f L2 %.3f PG %.3f\n",
                    round, chain(flat, probes_rand, 20, sink), chain(two, probes_rand, 20, sink),
                    chain(pc, probes_rand, 20, sink), chain(flat, probes_hot, 20, sink),
                    chain(two, probes_hot, 20, sink), chain(pc, probes_hot, 20, sink));
    std::printf("private after miss probes: %.2f MiB (flat table pages touched by misses count here)\n", private_mib());
    std::printf("sink=%llu\n", (unsigned long long)(sink & 1));
    return 0;
}
