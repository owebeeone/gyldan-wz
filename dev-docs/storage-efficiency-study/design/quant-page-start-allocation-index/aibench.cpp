// Micro-benchmark: dense per-8-byte AllocationIndex (same semantics as
// gyldan-generations/include/gyldan/generations/allocation_index.h:10-69) versus
// (a) the candidate per-4-KiB-page allocation-start table (u32 per page, forward parse),
// (b) the same table at finer block sizes (1 KiB, 256 B), and
// (c) a per-page entry plus a 1-bit-per-8-byte header-start bitmap (O(1) warm hits).
// All are run over REAL segment files written by the native Gyldan build, through
// read-only mappings of the empirical databases. Nothing in the project is touched.
//
// Build: cl /O2 /std:c++20 /EHsc aibench.cpp psapi.lib
// Usage: aibench.exe <label> <segment-file>...
#define NOMINMAX
#include <windows.h>
#include <psapi.h>
#include <intrin.h>

#include <algorithm>
#include <atomic>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <memory>
#include <random>
#include <stdexcept>
#include <string>
#include <type_traits>
#include <vector>

using u64 = std::uint64_t;
using u32 = std::uint32_t;
static constexpr u64 MAGIC = 0x67796c67616c6c31ULL; // detail::allocation_kind
static constexpr u64 FIRST_OBJECT = 4096;          // detail::first_object
static constexpr u64 PAGE = 4096;

static inline u64 be64(const std::byte *p) {
    u64 v;
    std::memcpy(&v, p, 8);
    return _byteswap_uint64(v);
}
struct Header { // 64-byte AllocationHeader, big-endian words
    u64 w[8];
};
static double now_ms() {
    using namespace std::chrono;
    return duration<double, std::milli>(steady_clock::now().time_since_epoch()).count();
}
static double private_mib() {
    PROCESS_MEMORY_COUNTERS_EX pmc{};
    pmc.cb = sizeof(pmc);
    GetProcessMemoryInfo(GetCurrentProcess(), reinterpret_cast<PROCESS_MEMORY_COUNTERS *>(&pmc),
                         sizeof(pmc));
    return pmc.PrivateUsage / 1048576.0;
}
static u64 page_faults() {
    PROCESS_MEMORY_COUNTERS pmc{};
    pmc.cb = sizeof(pmc);
    GetProcessMemoryInfo(GetCurrentProcess(), &pmc, sizeof(pmc));
    return pmc.PageFaultCount;
}
struct Damaged : std::runtime_error {
    using std::runtime_error::runtime_error;
};

// ---------------------------------------------------------------- dense (today)
struct DenseIndex {
    static constexpr const char *name = "dense8";
    std::unique_ptr<std::atomic<Header *>[]> entries_;
    u64 capacity_;
    explicit DenseIndex(u64 capacity)
        : entries_(std::make_unique<std::atomic<Header *>[]>(capacity / 8)), capacity_(capacity) {}
    static u64 bytes_for(u64 capacity) { return capacity; }
    void clear() noexcept {
        for (u64 i = 0; i < capacity_ / 8; ++i) entries_[i].store(nullptr, std::memory_order_relaxed);
    }
    void insert_raw(u64 offset, u64 size, Header *header) noexcept {
        const auto first = offset / 8;
        const auto end = (offset + size + 7) / 8;
        for (auto at = first; at < end; ++at) entries_[at].store(header, std::memory_order_release);
    }
    // registration API used by the allocator (prev_end unused by the dense index)
    void insert(std::byte *base, u64 /*prev_end*/, u64 header_at, u64 payload, u64 size) noexcept {
        insert_raw(payload, size, reinterpret_cast<Header *>(base + header_at));
    }
    static u64 stores_for(u64, u64 payload, u64 size) { return (payload + size + 7) / 8 - payload / 8; }
    Header *find(std::byte *base, u64 end, u64 at, u64 *parsed = nullptr) {
        if (at >= capacity_) return nullptr;
        if (auto *cached = entries_[at / 8].load(std::memory_order_acquire)) return cached;
        auto cursor = FIRST_OBJECT;
        while (cursor <= at && cursor + sizeof(Header) <= end) {
            Header header;
            std::memcpy(&header, base + cursor, sizeof(header));
            if (parsed) ++*parsed;
            const u64 kind = _byteswap_uint64(header.w[0]);
            if (kind != MAGIC) {
                if (kind != 0) throw Damaged("unknown_kind");
                cursor += 8;
                continue;
            }
            const auto payload = cursor + sizeof(header);
            const u64 size = _byteswap_uint64(header.w[1]);
            if (size == 0 || size > end - payload) throw Damaged("invalid_value");
            auto *found = reinterpret_cast<Header *>(base + cursor);
            insert_raw(payload, size, found);
            if (at >= payload && at - payload < size) return found;
            cursor = (payload + size + 7) & ~u64{7};
        }
        return nullptr;
    }
};

// ------------------------------------------------------ block-start table (candidate)
// entry[i] = 1 + offset of the first record (header) whose end (payload+size) lies
// beyond block_start(i): the record covering the block's first byte, else the first
// record starting in the block. 0 = unknown. Immutable once known for committed bytes.
template <u64 BLOCK> struct BlockIndex {
    static constexpr const char *name = BLOCK == 4096 ? "page4k" : BLOCK == 1024 ? "block1k" : BLOCK == 512 ? "block512" : BLOCK == 256 ? "block256" : "block64";
    std::unique_ptr<std::atomic<u32>[]> entries_;
    u64 capacity_, blocks_;
    explicit BlockIndex(u64 capacity)
        : entries_(std::make_unique<std::atomic<u32>[]>(capacity / BLOCK)), capacity_(capacity),
          blocks_(capacity / BLOCK) {}
    static u64 bytes_for(u64 capacity) { return capacity / BLOCK * 4; }
    void clear() noexcept {
        for (u64 i = 0; i < blocks_; ++i) entries_[i].store(0, std::memory_order_relaxed);
    }
    // prev_end: allocator cursor before this allocation (generations/allocation.h:84 `offset`).
    void insert(std::byte *, u64 prev_end, u64 header_at, u64 payload, u64 size) noexcept {
        const u64 end = payload + size;
        for (u64 p = (prev_end + BLOCK - 1) / BLOCK; p <= (end - 1) / BLOCK; ++p)
            entries_[p].store(static_cast<u32>(header_at + 1), std::memory_order_release);
    }
    static u64 stores_for(u64 prev_end, u64 payload, u64 size) {
        return (payload + size - 1) / BLOCK + 1 - (prev_end + BLOCK - 1) / BLOCK;
    }
    // Parse forward from `cursor` (a header or zero word) to resolve `at`; never past `at`.
    // Same damage checks as today's scan. Fills entries for blocks crossed when `fill`.
    Header *walk(std::byte *base, u64 end, u64 cursor, u64 prev_end, u64 at, bool fill, u64 *parsed) {
        while (cursor <= at && cursor + sizeof(Header) <= end) {
            const u64 kind = be64(base + cursor);
            if (parsed) ++*parsed;
            if (kind != MAGIC) {
                if (kind != 0) throw Damaged("unknown_kind");
                cursor += 8;
                continue;
            }
            const auto payload = cursor + sizeof(Header);
            const u64 size = be64(base + cursor + 8);
            if (size == 0 || size > end - payload) throw Damaged("invalid_value");
            if (fill) insert(base, prev_end, cursor, payload, size);
            const u64 rounded = (payload + size + 7) & ~u64{7};
            if (at < payload) return nullptr; // header bytes or gap
            if (at < rounded) return reinterpret_cast<Header *>(base + cursor);
            prev_end = payload + size;
            cursor = rounded;
        }
        return nullptr;
    }
    Header *find(std::byte *base, u64 end, u64 at, u64 *parsed = nullptr) {
        if (at >= capacity_ || at < FIRST_OBJECT) return nullptr;
        const u64 block = at / BLOCK;
        if (u32 e = entries_[block].load(std::memory_order_acquire))
            return walk(base, end, e - 1, block * BLOCK, at, false, parsed);
        u64 j = block; // cold: nearest known block below, else first_object (bounded by capacity)
        u32 e = 0;
        while (j > FIRST_OBJECT / BLOCK) {
            --j;
            if ((e = entries_[j].load(std::memory_order_acquire)) != 0) break;
        }
        if (e) return walk(base, end, e - 1, j * BLOCK, at, true, parsed);
        return walk(base, end, FIRST_OBJECT, FIRST_OBJECT, at, true, parsed);
    }
};

// ---------------------------------------- page entry + 1-bit-per-8-B header-start bitmap
// Warm lookup = highest set bit <= at within the page (<= 8 words), then a 1-step check.
struct BitmapIndex {
    static constexpr const char *name = "page4k+bitmap";
    BlockIndex<PAGE> pages_;
    std::unique_ptr<std::atomic<u64>[]> bits_;
    explicit BitmapIndex(u64 capacity)
        : pages_(capacity), bits_(std::make_unique<std::atomic<u64>[]>(capacity / 8 / 64)) {}
    static u64 bytes_for(u64 capacity) { return capacity / 1024 + capacity / 64; }
    void clear() noexcept {
        pages_.clear();
        for (u64 i = 0; i < pages_.capacity_ / 512; ++i) bits_[i].store(0, std::memory_order_relaxed);
    }
    void mark(u64 header_at) noexcept {
        const u64 g = header_at / 8;
        const u64 bit = u64{1} << (g & 63);
        if (!(bits_[g >> 6].load(std::memory_order_relaxed) & bit))
            bits_[g >> 6].fetch_or(bit, std::memory_order_release);
    }
    void insert(std::byte *base, u64 prev_end, u64 header_at, u64 payload, u64 size) noexcept {
        mark(header_at);
        pages_.insert(base, prev_end, header_at, payload, size);
    }
    static u64 stores_for(u64 prev_end, u64 payload, u64 size) {
        return 1 + BlockIndex<PAGE>::stores_for(prev_end, payload, size);
    }
    Header *walk(std::byte *base, u64 end, u64 cursor, u64 prev_end, u64 at, u64 *parsed) {
        while (cursor <= at && cursor + sizeof(Header) <= end) {
            const u64 kind = be64(base + cursor);
            if (parsed) ++*parsed;
            if (kind != MAGIC) {
                if (kind != 0) throw Damaged("unknown_kind");
                cursor += 8;
                continue;
            }
            const auto payload = cursor + sizeof(Header);
            const u64 size = be64(base + cursor + 8);
            if (size == 0 || size > end - payload) throw Damaged("invalid_value");
            insert(base, prev_end, cursor, payload, size);
            const u64 rounded = (payload + size + 7) & ~u64{7};
            if (at < payload) return nullptr;
            if (at < rounded) return reinterpret_cast<Header *>(base + cursor);
            prev_end = payload + size;
            cursor = rounded;
        }
        return nullptr;
    }
    Header *find(std::byte *base, u64 end, u64 at, u64 *parsed = nullptr) {
        if (at >= pages_.capacity_ || at < FIRST_OBJECT) return nullptr;
        const u64 g = at / 8;
        u64 word = g >> 6;
        const u64 first_word = (at / PAGE) * (PAGE / 8 / 64);
        u64 w = bits_[word].load(std::memory_order_acquire) & (~u64{0} >> (63 - (g & 63)));
        while (!w && word > first_word) w = bits_[--word].load(std::memory_order_acquire);
        if (w) {
            unsigned long top;
            _BitScanReverse64(&top, w);
            const u64 h = (word * 64 + top) * 8;
            // fast path: the nearest known header <= at is usually the holder's record
            const u64 size = be64(base + h + 8);
            const u64 payload = h + 64;
            if (parsed) ++*parsed;
            if (at < payload) return nullptr;
            if (at < ((payload + size + 7) & ~u64{7})) return reinterpret_cast<Header *>(base + h);
            return walk(base, end, (payload + size + 7) & ~u64{7}, payload + size, at, parsed);
        }
        const u64 page = at / PAGE;
        if (u32 e = pages_.entries_[page].load(std::memory_order_acquire))
            return walk(base, end, e - 1, page * PAGE, at, parsed);
        u64 j = page;
        u32 e = 0;
        while (j > FIRST_OBJECT / PAGE) {
            --j;
            if ((e = pages_.entries_[j].load(std::memory_order_acquire)) != 0) break;
        }
        if (e) return walk(base, end, e - 1, j * PAGE, at, parsed);
        return walk(base, end, FIRST_OBJECT, FIRST_OBJECT, at, parsed);
    }
};

// ------------------------------------------------------------------ segment files
struct Record {
    u64 header, payload, size, gen, prev_end;
};
struct Seg {
    std::string path;
    HANDLE file = INVALID_HANDLE_VALUE, map = nullptr;
    std::byte *base = nullptr;
    u64 capacity = 0;
    std::vector<Record> recs;
    u64 used_end = FIRST_OBJECT;
};
static std::byte *map_view(Seg &s) {
    auto *v = static_cast<std::byte *>(MapViewOfFile(s.map, FILE_MAP_READ, 0, 0, 0));
    if (!v) throw std::runtime_error("MapViewOfFile");
    return v;
}
static void open_seg(Seg &s) {
    std::wstring w(s.path.begin(), s.path.end());
    s.file = CreateFileW(w.c_str(), GENERIC_READ, FILE_SHARE_READ | FILE_SHARE_WRITE | FILE_SHARE_DELETE,
                         nullptr, OPEN_EXISTING, FILE_ATTRIBUTE_NORMAL, nullptr);
    if (s.file == INVALID_HANDLE_VALUE) throw std::runtime_error("open " + s.path);
    LARGE_INTEGER sz;
    GetFileSizeEx(s.file, &sz);
    s.capacity = static_cast<u64>(sz.QuadPart);
    s.map = CreateFileMappingW(s.file, nullptr, PAGE_READONLY, 0, 0, nullptr);
    if (!s.map) throw std::runtime_error("CreateFileMapping");
    s.base = map_view(s);
    u64 cursor = FIRST_OBJECT, prev_end = FIRST_OBJECT;
    while (cursor + 64 <= s.capacity) {
        const u64 kind = be64(s.base + cursor);
        if (kind != MAGIC) {
            if (kind != 0) {
                std::fprintf(stderr, "anomaly in %s at %llu\n", s.path.c_str(), cursor);
                break;
            }
            cursor += 8;
            continue;
        }
        Record r{cursor, cursor + 64, be64(s.base + cursor + 8), be64(s.base + cursor + 32), prev_end};
        s.recs.push_back(r);
        prev_end = r.payload + r.size;
        cursor = (prev_end + 7) & ~u64{7};
    }
    s.used_end = prev_end;
}
template <class F> static double median_ms(int reps, F &&f) {
    std::vector<double> t;
    for (int i = 0; i < reps; ++i) {
        const double a = now_ms();
        f();
        t.push_back(now_ms() - a);
    }
    std::sort(t.begin(), t.end());
    return t[t.size() / 2];
}

struct Q {
    u32 seg;
    u64 at;
};

static std::vector<Seg> segs;
static u64 cap = 0;

static Header *reference(Seg &s, u64 at) {
    auto it = std::upper_bound(s.recs.begin(), s.recs.end(), at,
                               [](u64 v, const Record &r) { return v < r.payload; });
    if (it == s.recs.begin()) return nullptr;
    --it;
    return at < ((it->payload + it->size + 7) & ~u64{7}) ? reinterpret_cast<Header *>(s.base + it->header)
                                                         : nullptr;
}

template <class Index>
static void bench(const char *sep, const std::vector<Q> &rnd, const std::vector<Q> &hot, std::mt19937_64 &rng) {
    const u64 nseg = segs.size();
    std::printf("%s\"%s\":{\"bytes_per_segment\":%llu", sep, Index::name, Index::bytes_for(cap));
    // ---- B1 lifecycle per context: one index per attached segment (ctor zeroes, dtor frees)
    {
        const int reps = 15;
        std::vector<std::unique_ptr<Index>> v;
        const double p0 = private_mib();
        const u64 f0 = page_faults();
        for (u64 i = 0; i < nseg; ++i) v.push_back(std::make_unique<Index>(cap));
        const u64 faults = page_faults() - f0;
        const double p1 = private_mib();
        v.clear();
        std::vector<double> c, x;
        for (int r = 0; r < reps; ++r) {
            double a = now_ms();
            for (u64 i = 0; i < nseg; ++i) v.push_back(std::make_unique<Index>(cap));
            double b = now_ms();
            v.clear();
            double e = now_ms();
            c.push_back(b - a);
            x.push_back(e - b);
        }
        std::sort(c.begin(), c.end());
        std::sort(x.begin(), x.end());
        std::printf(",\"ctx_private_mib\":%.3f,\"ctx_faults\":%llu,\"ctx_ctor_ms\":%.4f,\"ctx_dtor_ms\":%.4f",
                    p1 - p0, faults, c[reps / 2], x[reps / 2]);
    }
    // ---- B5 clear() on unmap, per segment
    {
        Index d(cap);
        std::printf(",\"clear_ms_per_segment\":%.5f", median_ms(15, [&] { d.clear(); }));
    }
    // ---- B2 cold first lookup near the frontier of every segment (fresh context + fresh mapping)
    {
        double fresh = 0, warm = 0;
        u64 parsed = 0, faults = 0;
        for (auto &s : segs) {
            if (s.recs.empty()) continue;
            const u64 at = s.recs.back().payload + 8;
            std::vector<double> a, b;
            for (int r = 0; r < 7; ++r) {
                Index di(cap);
                auto *v1 = map_view(s);
                const u64 f0 = page_faults();
                u64 n = 0;
                double t = now_ms();
                auto *h = di.find(v1, s.capacity, at, &n);
                a.push_back(now_ms() - t);
                if (r == 0) {
                    faults += page_faults() - f0;
                    parsed += n;
                }
                if (!h || (reinterpret_cast<std::byte *>(h) - v1) != static_cast<long long>(s.recs.back().header))
                    std::fprintf(stderr, "MISMATCH cold %s\n", Index::name);
                UnmapViewOfFile(v1);
                Index d2(cap);
                t = now_ms();
                d2.find(s.base, s.capacity, at);
                b.push_back(now_ms() - t);
            }
            std::sort(a.begin(), a.end());
            std::sort(b.begin(), b.end());
            fresh += a[3];
            warm += b[3];
        }
        std::printf(",\"cold_tail_lookup_freshmap_ms_sum\":%.3f,\"cold_tail_lookup_warmmap_ms_sum\":%.3f,"
                    "\"cold_tail_parsed_words\":%llu,\"cold_tail_faults\":%llu",
                    fresh, warm, parsed, faults);
    }
    // ---- correctness: every 8-aligned offset of every used prefix, cold index, random order
    // (dense is the reference semantics; its miss path rescans per miss, so it is skipped)
    if constexpr (!std::is_same_v<Index, DenseIndex>) {
        u64 mism = 0, checked = 0;
        for (auto &s : segs) {
            Index ix(cap);
            std::vector<u64> offs;
            for (u64 at = 0; at < std::min<u64>(s.used_end + 4096, s.capacity); at += 8) offs.push_back(at);
            std::shuffle(offs.begin(), offs.end(), rng);
            for (u64 at : offs) {
                Header *want = at < FIRST_OBJECT ? nullptr : reference(s, at);
                if (ix.find(s.base, s.capacity, at) != want) ++mism;
                ++checked;
            }
        }
        std::printf(",\"verify_checked\":%llu,\"verify_mismatch\":%llu", checked, mism);
    }
    // ---- B3 warm hits (random over whole DB) and hot hits (small working set)
    {
        std::vector<std::unique_ptr<Index>> ix;
        for (auto &s : segs) {
            ix.push_back(std::make_unique<Index>(cap));
            for (auto &r : s.recs) ix.back()->insert(s.base, r.prev_end, r.header, r.payload, r.size);
        }
        auto run = [&](const std::vector<Q> &qs, int passes) {
            u64 sink = 0;
            double t = now_ms();
            for (int p = 0; p < passes; ++p)
                for (auto &q : qs) {
                    Header *h = ix[q.seg]->find(segs[q.seg].base, segs[q.seg].capacity, q.at);
                    sink += h ? be64(reinterpret_cast<std::byte *>(h) + 8) : 0; // caller reads size
                }
            const double ns = (now_ms() - t) * 1e6 / (double(qs.size()) * passes);
            return std::pair{ns, sink};
        };
        auto [rnd_ns, s1] = run(rnd, 1);
        run(hot, 2);
        auto [hot_ns, s2] = run(hot, 200);
        std::vector<u32> st;
        u64 steps = 0;
        for (auto &q : rnd) {
            u64 n = 0;
            ix[q.seg]->find(segs[q.seg].base, segs[q.seg].capacity, q.at, &n);
            st.push_back(static_cast<u32>(n));
            steps += n;
        }
        std::sort(st.begin(), st.end());
        std::printf(",\"hit_random_ns\":%.2f,\"hit_hot_ns\":%.2f,\"hit_steps_mean\":%.2f,\"hit_steps_p99\":%u,"
                    "\"hit_steps_max\":%u,\"sink\":%llu",
                    rnd_ns, hot_ns, double(steps) / rnd.size(), st[st.size() * 99 / 100], st.back(), (s1 + s2) & 1);
    }
    // ---- B4 registration: insert every record into fresh (already faulted) indexes
    {
        std::vector<std::unique_ptr<Index>> ix;
        for (auto &s : segs) ix.push_back(std::make_unique<Index>(cap));
        u64 stores = 0, maxgen = 0, recent = 0, recent_stores = 0;
        for (auto &s : segs)
            for (auto &r : s.recs) maxgen = std::max(maxgen, r.gen);
        for (auto &s : segs)
            for (auto &r : s.recs) {
                const u64 n = Index::stores_for(r.prev_end, r.payload, r.size);
                stores += n;
                if (r.gen + 200 > maxgen) {
                    ++recent;
                    recent_stores += n;
                }
            }
        double t = now_ms();
        for (size_t si = 0; si < segs.size(); ++si)
            for (auto &r : segs[si].recs) ix[si]->insert(segs[si].base, r.prev_end, r.header, r.payload, r.size);
        const double ms = now_ms() - t;
        std::printf(",\"reg_stores_total\":%llu,\"reg_ms_total\":%.4f,\"reg_ns_per_record\":%.2f,"
                    "\"reg_stores_last200gens\":%llu,\"records_last200gens\":%llu",
                    stores, ms, ms * 1e6 / std::max<u64>(1, [&] { u64 n = 0; for (auto &s : segs) n += s.recs.size(); return n; }()),
                    recent_stores, recent);
    }
    std::printf("}");
}

int main(int argc, char **argv) {
    if (argc < 3) {
        std::fprintf(stderr, "usage: aibench label seg...\n");
        return 2;
    }
    const std::string label = argv[1];
    segs.resize(argc - 2);
    for (int i = 2; i < argc; ++i) {
        segs[i - 2].path = argv[i];
        open_seg(segs[i - 2]);
    }
    cap = segs[0].capacity;
    u64 nrec = 0, used = 0, maxgen = 0;
    for (auto &s : segs) {
        nrec += s.recs.size();
        used += s.used_end - FIRST_OBJECT;
        for (auto &r : s.recs) maxgen = std::max(maxgen, r.gen);
    }
    std::printf("{\"label\":\"%s\",\"segments\":%zu,\"capacity\":%llu,\"records\":%llu,\"used_bytes\":%llu,"
                "\"max_generation\":%llu",
                label.c_str(), segs.size(), cap, nrec, used, maxgen);
    {
        std::vector<u32> per_page;
        u64 max_hdr = 0, gapmax = 0;
        for (auto &s : segs) {
            std::vector<u32> cnt(s.capacity / PAGE, 0);
            for (auto &r : s.recs) cnt[r.header / PAGE]++;
            for (u64 p = 1; p * PAGE < s.used_end; ++p) {
                per_page.push_back(cnt[p]);
                max_hdr = std::max<u64>(max_hdr, cnt[p]);
            }
            for (size_t k = 1; k < s.recs.size(); ++k)
                gapmax = std::max<u64>(gapmax, (s.recs[k].header - ((s.recs[k - 1].payload + s.recs[k - 1].size + 7) & ~u64{7})) / 8);
        }
        double mean = 0;
        for (auto c : per_page) mean += c;
        mean /= std::max<size_t>(per_page.size(), 1);
        std::sort(per_page.begin(), per_page.end());
        std::printf(",\"pages_used\":%zu,\"headers_per_page_mean\":%.2f,\"headers_per_page_p99\":%u,"
                    "\"headers_per_page_max\":%llu,\"max_zero_word_gap\":%llu",
                    per_page.size(), mean, per_page.empty() ? 0 : per_page[per_page.size() * 99 / 100], max_hdr, gapmax);
    }
    std::mt19937_64 rng(42);
    std::vector<std::pair<u32, u32>> all;
    for (u32 si = 0; si < segs.size(); ++si)
        for (u32 k = 0; k < segs[si].recs.size(); ++k) all.push_back({si, k});
    auto holder = [&](std::pair<u32, u32> sk) {
        const auto &r = segs[sk.first].recs[sk.second];
        return Q{sk.first, r.payload + 8 * (rng() % std::max<u64>(1, r.size / 8))};
    };
    std::vector<Q> rnd, hot;
    for (int i = 0; i < 1'000'000; ++i) rnd.push_back(holder(all[rng() % all.size()]));
    // hot working set: 2,000 holders drawn from the newest ~2% of records (recent nodes)
    for (int i = 0; i < 2000; ++i) {
        const size_t recent = std::max<size_t>(1, all.size() / 50);
        hot.push_back(holder(all[all.size() - 1 - rng() % recent]));
    }
    std::shuffle(hot.begin(), hot.end(), rng);
    bench<DenseIndex>(",\"idx\":{", rnd, hot, rng);
    bench<BlockIndex<4096>>(",", rnd, hot, rng);
    bench<BlockIndex<1024>>(",", rnd, hot, rng);
    bench<BlockIndex<256>>(",", rnd, hot, rng);
    bench<BlockIndex<64>>(",", rnd, hot, rng);
    bench<BitmapIndex>(",", rnd, hot, rng);
    std::printf("}}\n");
    return 0;
}
