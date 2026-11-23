// Micro-benchmarks for the per-transaction work a fresh writer SegmentFiles
// context does (gyldan-mapped/include/gyldan/mapped/segment_files.h) and that a
// persistent writer context would skip. Read-only use of the workspace headers:
// only gyldan-base/include/gyldan/base/crc32c.h is compiled in, unchanged.
//
// Usage: ctx_bench.exe <sealed segment file copy>
#include <windows.h>
#include <psapi.h>
#include <nmmintrin.h>

#include <algorithm>
#include <array>
#include <atomic>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <memory>
#include <vector>

#include "gyldan/base/crc32c.h"

using clk = std::chrono::steady_clock;

static double ms_since(clk::time_point t0) {
    return std::chrono::duration<double, std::milli>(clk::now() - t0).count();
}

static unsigned long long faults() {
    PROCESS_MEMORY_COUNTERS pmc{};
    GetProcessMemoryInfo(GetCurrentProcess(), &pmc, sizeof(pmc));
    return pmc.PageFaultCount;
}

template <class F> static void bench(const char *name, int reps, F &&f, double bytes = 0) {
    std::vector<double> xs;
    std::vector<unsigned long long> fs;
    f();  // warm-up
    for (int i = 0; i < reps; ++i) {
        const auto f0 = faults();
        const auto t0 = clk::now();
        f();
        xs.push_back(ms_since(t0));
        fs.push_back(faults() - f0);
    }
    std::sort(xs.begin(), xs.end());
    std::sort(fs.begin(), fs.end());
    const double med = xs[xs.size() / 2];
    std::printf("{\"name\":\"%s\",\"median_ms\":%.4f,\"p10_ms\":%.4f,\"p90_ms\":%.4f,\"faults_median\":%llu",
                name, med, xs[xs.size() / 10], xs[(xs.size() * 9) / 10], fs[fs.size() / 2]);
    if (bytes > 0) {
        std::printf(",\"gb_per_s\":%.3f", bytes / (med / 1e3) / 1e9);
    }
    std::printf("}\n");
    std::fflush(stdout);
}

// ---- hardware CRC-32C (SSE4.2), same polynomial/initial/final as base::Crc32c
static std::uint32_t hw_crc1(const std::uint8_t *p, std::size_t n) {
    std::uint64_t c = 0xFFFFFFFFu;
    while (n >= 8) {
        std::uint64_t v;
        std::memcpy(&v, p, 8);
        c = _mm_crc32_u64(c, v);
        p += 8;
        n -= 8;
    }
    std::uint32_t c32 = static_cast<std::uint32_t>(c);
    while (n--) c32 = _mm_crc32_u8(c32, *p++);
    return c32 ^ 0xFFFFFFFFu;
}

// Three independent streams (throughput of the interleaved form; the final
// O(1) combine of the three partial CRCs is omitted, it costs ~100 ns).
static std::uint32_t hw_crc3(const std::uint8_t *p, std::size_t n) {
    const std::size_t third = (n / 24) * 8;
    std::uint64_t a = 0xFFFFFFFFu, b = 0, c = 0;
    const std::uint8_t *pa = p, *pb = p + third, *pc = p + 2 * third;
    for (std::size_t i = 0; i < third; i += 8) {
        std::uint64_t va, vb, vc;
        std::memcpy(&va, pa + i, 8);
        std::memcpy(&vb, pb + i, 8);
        std::memcpy(&vc, pc + i, 8);
        a = _mm_crc32_u64(a, va);
        b = _mm_crc32_u64(b, vb);
        c = _mm_crc32_u64(c, vc);
    }
    std::uint32_t t = static_cast<std::uint32_t>(a ^ b ^ c);
    for (std::size_t i = 3 * third; i < n; ++i) t = _mm_crc32_u8(t, p[i]);
    return t;
}

static std::uint32_t sw_crc(const std::uint8_t *p, std::size_t n) {
    const auto v = gyldan::base::Crc32c::of(gyldan::base::ByteView(p, n));
    std::uint32_t out;
    std::memcpy(&out, &v, 4);
    return out;
}

struct FakeContext {  // the two 65536-entry arrays of SegmentFiles::context
    std::array<std::atomic<void *>, 65536> slots{};
    std::array<std::atomic<std::byte *>, 65536> bases{};
};

static volatile std::uint64_t sink;

static std::uint64_t be64(const std::uint8_t *p) {
    std::uint64_t v;
    std::memcpy(&v, p, 8);
    return _byteswap_uint64(v);
}

// Emulates AllocationIndex::find(view, offset) on a cold index for an offset
// at the end of the used body (gyldan-generations/.../allocation_index.h:37-66):
// walk every header from first_object, insert size/8 entries per allocation.
static std::size_t cold_index_walk(const std::uint8_t *base, std::size_t used_end,
                                   std::atomic<const void *> *entries) {
    static const std::uint8_t magic[8] = {'g', 'y', 'l', 'g', 'a', 'l', 'l', '1'};
    std::size_t cursor = 4096, allocs = 0;
    while (cursor + 64 <= used_end) {
        if (std::memcmp(base + cursor, magic, 8) != 0) {
            cursor += 8;
            continue;
        }
        const std::size_t size = static_cast<std::size_t>(be64(base + cursor + 8));
        const std::size_t payload = cursor + 64;
        if (size == 0 || size > used_end - payload) break;
        for (std::size_t at = payload / 8, end = (payload + size + 7) / 8; at < end; ++at)
            entries[at].store(base + cursor, std::memory_order_release);
        ++allocs;
        cursor = (payload + size + 7) & ~std::size_t{7};
    }
    return allocs;
}

int main(int argc, char **argv) {
    if (argc < 2) {
        std::fprintf(stderr, "usage: ctx_bench <segment file>\n");
        return 2;
    }
    const std::size_t seg = 4u << 20;
    // ---- in-memory CRC throughput on a 4 MiB buffer filled from the real file
    std::vector<std::uint8_t> buf(seg);
    {
        FILE *f = std::fopen(argv[1], "rb");
        std::fread(buf.data(), 1, seg, f);
        std::fclose(f);
    }
    std::size_t used_end = seg;
    while (used_end > 4096 && buf[used_end - 1] == 0) --used_end;
    used_end = (used_end + 7) & ~std::size_t{7};
    const std::size_t body = used_end - 4096;
    std::printf("{\"name\":\"segment\",\"used_end\":%zu,\"body\":%zu}\n", used_end, body);
    if (sw_crc(buf.data() + 4096, body) != hw_crc1(buf.data() + 4096, body)) {
        std::printf("{\"error\":\"hw/sw crc mismatch\"}\n");
        return 1;
    }
    bench("crc_sw_4MiB_heap", 31, [&] { sink = sw_crc(buf.data() + 4096, body); }, double(body));
    bench("crc_hw1_4MiB_heap", 31, [&] { sink = hw_crc1(buf.data() + 4096, body); }, double(body));
    bench("crc_hw3_4MiB_heap", 31, [&] { sink = hw_crc3(buf.data() + 4096, body); }, double(body));
    bench("crc_sw_248B_head", 2001, [&] { for (int i = 0; i < 1000; ++i) sink = sw_crc(buf.data() + 4096 + i, 248); });
    bench("crc_hw1_248B_head", 2001, [&] { for (int i = 0; i < 1000; ++i) sink = hw_crc1(buf.data() + 4096 + i, 248); });

    // ---- per-context allocations
    bench("alloc_index_4MiB_make_unique_zero_free", 31, [&] {
        auto p = std::make_unique<std::atomic<const void *>[]>(seg / 8);
        sink = reinterpret_cast<std::uintptr_t>(p[12345].load(std::memory_order_relaxed));
    });
    bench("alloc_index_64MiB_make_unique_zero_free", 11, [&] {
        auto p = std::make_unique<std::atomic<const void *>[]>((64u << 20) / 8);
        sink = reinterpret_cast<std::uintptr_t>(p[12345].load(std::memory_order_relaxed));
    });
    bench("context_arrays_1MiB_make_shared", 31, [&] {
        auto p = std::make_shared<FakeContext>();
        sink = reinterpret_cast<std::uintptr_t>(p->slots[77].load(std::memory_order_relaxed));
    });

    // ---- fresh file mapping of a page-cached sealed segment
    const auto open_map = [&](HANDLE &file, HANDLE &section) -> const std::uint8_t * {
        file = CreateFileA(argv[1], GENERIC_READ, FILE_SHARE_READ | FILE_SHARE_WRITE | FILE_SHARE_DELETE,
                           nullptr, OPEN_EXISTING, FILE_ATTRIBUTE_NORMAL, nullptr);
        section = CreateFileMappingA(file, nullptr, PAGE_READONLY, 0, 0, nullptr);
        return static_cast<const std::uint8_t *>(MapViewOfFile(section, FILE_MAP_READ, 0, 0, seg));
    };
    const auto close_map = [&](HANDLE file, HANDLE section, const std::uint8_t *view) {
        UnmapViewOfFile(view);
        CloseHandle(section);
        CloseHandle(file);
    };
    bench("map_unmap_only", 51, [&] {
        HANDLE f, s;
        auto *v = open_map(f, s);
        close_map(f, s, v);
    });
    bench("map_touch_pages_unmap", 51, [&] {
        HANDLE f, s;
        auto *v = open_map(f, s);
        std::uint64_t acc = 0;
        for (std::size_t o = 4096; o < used_end; o += 4096) acc += v[o];
        sink = acc;
        close_map(f, s, v);
    });
    bench("map_crc_sw_unmap (admission today)", 31, [&] {
        HANDLE f, s;
        auto *v = open_map(f, s);
        sink = sw_crc(v + 4096, body);
        close_map(f, s, v);
    }, double(body));
    bench("map_crc_hw3_unmap (admission with hw crc)", 31, [&] {
        HANDLE f, s;
        auto *v = open_map(f, s);
        sink = hw_crc3(v + 4096, body);
        close_map(f, s, v);
    }, double(body));
    bench("map_protect_ro_unmap", 51, [&] {
        HANDLE f, s;
        auto *v = open_map(f, s);
        DWORD old;
        VirtualProtect(const_cast<std::uint8_t *>(v), seg, PAGE_READONLY, &old);
        close_map(f, s, v);
    });
    {
        HANDLE f, s;
        auto *v = open_map(f, s);
        auto idx = std::make_unique<std::atomic<const void *>[]>(seg / 8);
        std::size_t allocs = cold_index_walk(v, used_end, idx.get());
        std::printf("{\"name\":\"index_walk_allocations\",\"allocations\":%zu}\n", allocs);
        bench("cold_index_walk_prefaulted_view", 31, [&] {
            auto fresh = std::make_unique<std::atomic<const void *>[]>(seg / 8);
            const auto t0 = clk::now();
            sink = cold_index_walk(v, used_end, fresh.get());
            (void)t0;
        });
        bench("index_alloc_only_for_walk_baseline", 31, [&] {
            auto fresh = std::make_unique<std::atomic<const void *>[]>(seg / 8);
            sink = reinterpret_cast<std::uintptr_t>(fresh[5].load(std::memory_order_relaxed));
        });
        close_map(f, s, v);
    }
    bench("map_coldwalk_unmap (fresh mapping, fresh index, no crc)", 31, [&] {
        HANDLE f, s;
        auto *v = open_map(f, s);
        auto fresh = std::make_unique<std::atomic<const void *>[]>(seg / 8);
        sink = cold_index_walk(v, used_end, fresh.get());
        close_map(f, s, v);
    });
    bench("full_fresh_segment (map+index alloc+crc_sw+walk+unmap)", 31, [&] {
        HANDLE f, s;
        auto *v = open_map(f, s);
        auto fresh = std::make_unique<std::atomic<const void *>[]>(seg / 8);
        sink = sw_crc(v + 4096, body);
        sink = cold_index_walk(v, used_end, fresh.get());
        close_map(f, s, v);
    });
    // warm persistent equivalent: index and mapping already populated -> find() is one load
    {
        HANDLE f, s;
        auto *v = open_map(f, s);
        auto idx = std::make_unique<std::atomic<const void *>[]>(seg / 8);
        cold_index_walk(v, used_end, idx.get());
        bench("warm_index_find_x1000", 2001, [&] {
            std::uint64_t acc = 0;
            for (std::size_t i = 0; i < 1000; ++i)
                acc += reinterpret_cast<std::uintptr_t>(idx[(4096 + i * 4093) % (used_end / 8)].load(std::memory_order_acquire));
            sink = acc;
        });
        close_map(f, s, v);
    }
    // ---- protection toggle of a dirty, resident read-write frontier view
    // (persistent context: downgrade at lock release, restore at acquisition)
    {
        char tmp[MAX_PATH];
        GetTempFileNameA(".", "pwc", 0, tmp);
        HANDLE f = CreateFileA(tmp, GENERIC_READ | GENERIC_WRITE, 0, nullptr, CREATE_ALWAYS,
                               FILE_ATTRIBUTE_TEMPORARY | FILE_FLAG_DELETE_ON_CLOSE, nullptr);
        LARGE_INTEGER sz;
        sz.QuadPart = seg;
        SetFilePointerEx(f, sz, nullptr, FILE_BEGIN);
        SetEndOfFile(f);
        HANDLE s = CreateFileMappingA(f, nullptr, PAGE_READWRITE, 0, 0, nullptr);
        auto *v = static_cast<std::uint8_t *>(MapViewOfFile(s, FILE_MAP_WRITE, 0, 0, seg));
        for (std::size_t o = 0; o < seg; o += 4096) v[o] = 1;
        bench("protect_toggle_dirty_rw_view_4MiB (RO then RW)", 101, [&] {
            DWORD old;
            VirtualProtect(v, seg, PAGE_READONLY, &old);
            VirtualProtect(v, seg, PAGE_READWRITE, &old);
        });
        bench("truncate_index_15KB_above_floor", 2001, [&] {
            static auto idx = std::make_unique<std::atomic<const void *>[]>(seg / 8);
            for (std::size_t i = 300000; i < 300000 + 15 * 1024 / 8; ++i)
                idx[i].store(nullptr, std::memory_order_relaxed);
        });
        UnmapViewOfFile(v);
        CloseHandle(s);
        CloseHandle(f);
    }
    return 0;
}
