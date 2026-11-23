// quant-stored-ref-fast-path, mode-split bench over the REAL headers.
//   build <dir> <rows> <batch>         create + populate + drain seals, keep the folder
//   read  <dir> <rows> <reads> <rounds> reader context (as NativeUnitStorage's reader_space)
//   write <dir> <rows> <commits>        writer context on a (copied) folder: one-key commits
// The on-disk format is identical for all variants, so every variant reads the same
// database. Variants: original workspace headers ("before") or scratch overlay with
// QSR_A/QSR_B/QSR_C. Nothing in the workspace is modified.
#include <gyldan/qsr_count.h>
#include <gyldan/mapped/mapped.h>
#include <gyldan/engine/storage.h>

#include <algorithm>
#include <chrono>
#include <cstdio>
#include <cstring>
#include <filesystem>
#include <memory>
#include <random>
#include <string>
#include <vector>

namespace m = gyldan::mapped;
namespace g = gyldan::generations;
namespace b = gyldan::base;
namespace c = gyldan::catalog;
namespace f = gyldan::files;
namespace e = gyldan::engine;

using Space = m::SegmentFiles<>;
#ifdef QSR_UNCHECKED
constexpr auto kCheck = g::Checking::unchecked;
#else
constexpr auto kCheck = g::Checking::checked;
#endif
using Base = g::GenerationStore<Space, g::HeapLock, kCheck>;
using Storage = e::UnitStorage<Base>;
using clk = std::chrono::steady_clock;

static b::Uuid uuid(std::uint64_t value) {
    b::Uuid::Bytes bytes{};
    for (std::size_t i = 0; i < 8; ++i) {
        bytes[15 - i] = static_cast<std::uint8_t>(value & 255);
        value >>= 8;
    }
    return b::Uuid::from_bytes(bytes);
}

static m::UnitSpec spec() {
    return {{c::DatabaseStem::from_text("qsr"),
             {c::DatabaseId::from_uuid(uuid(11)), c::UnitId::from_uuid(uuid(11)), {}}},
            c::WorkingSetId::from_uuid(uuid(12)),
            m::Tier::of(1),
            m::SegmentSize::standard()};
}

static std::uint64_t mix(std::uint64_t x) {
    x += 0x9e3779b97f4a7c15ull;
    x = (x ^ (x >> 30)) * 0xbf58476d1ce4e5b9ull;
    x = (x ^ (x >> 27)) * 0x94d049bb133111ebull;
    return x ^ (x >> 31);
}

static std::array<std::byte, 20> key_of(std::uint64_t i) {
    std::array<std::byte, 20> k{};
    const char prefix[4] = {'5', '/', 'q', '/'};
    std::memcpy(k.data(), prefix, 4);
    const auto a = mix(i), bb = mix(i ^ 0x5555);
    std::memcpy(k.data() + 4, &a, 8);
    std::memcpy(k.data() + 12, &bb, 8);
    return k;
}

static double us(clk::duration d) {
    return std::chrono::duration<double, std::micro>(d).count();
}

static void reset_counters() {
    for (auto &v : qsr::counters) {
        v = 0;
    }
}

static void dump_counters(const char *label, double divisor) {
#ifdef QSR_COUNT
    std::printf("  counters/%s:", label);
    for (int i = 0; i < qsr::count_; ++i) {
        std::printf(" %s=%.2f", qsr::names[i], qsr::counters[i] / divisor);
    }
    std::printf("\n");
#else
    (void)label;
    (void)divisor;
#endif
}

static double median(std::vector<double> x) {
    std::sort(x.begin(), x.end());
    return x[x.size() / 2];
}

static double quantile(std::vector<double> x, double q) {
    std::sort(x.begin(), x.end());
    return x[static_cast<std::size_t>(q * (x.size() - 1))];
}

static f::DiskFolders::folder open_folder(f::DiskFolders &folders, const std::string &dir) {
    std::filesystem::create_directories(dir);
    return folders.open(f::FolderPath::from_native(std::filesystem::path(dir)));
}

static int build(const std::string &dir, std::uint64_t rows, std::uint64_t batch) {
    f::DiskFolders folders;
    auto folder = open_folder(folders, dir);
    auto space = Space::create_unit(folder, spec());
    space.record_boot();
    const auto segments = static_cast<std::uint16_t>(4 + rows * 1800 / (4u << 20));
    space.prepare_through(m::SegmentNumber::at(segments));
    auto base = std::make_shared<Base>(space, g::HeapLock::Name{});
    Storage storage(base);
    const auto t0 = clk::now();
    double put_us = 0;
    for (std::uint64_t i = 0; i < rows;) {
        auto writer = storage.begin();
        const auto tp = clk::now();
        for (std::uint64_t j = 0; j < batch && i < rows; ++j, ++i) {
            std::array<std::byte, 8> v{};
            std::memcpy(v.data(), &i, 8);
            writer->put(key_of(i), v);
        }
        put_us += us(clk::now() - tp);
        writer->commit();
    }
    int sealed = 0;
    for (;;) {
        const auto r = base->space().seal_next();
        if (r.progress == m::SealProgress::idle ||
            r.progress == m::SealProgress::protection_failed) {
            break;
        }
        ++sealed;
    }
    const auto mark = base->latest().snapshot().allocation_mark();
    std::printf("build: rows=%llu batch=%llu %.1f s, put %.1f us/row; mark segment %u next_free "
                "%llu; prepared %u; seals %d\n",
                (unsigned long long)rows, (unsigned long long)batch, us(clk::now() - t0) / 1e6,
                put_us / rows, (unsigned)b::NumberAccess::raw(mark.segment()),
                (unsigned long long)b::NumberAccess::raw(mark.next_free()), (unsigned)segments,
                sealed);
    return 0;
}

static std::vector<std::array<std::byte, 20>> pick_keys(std::uint64_t rows, std::uint64_t n,
                                                        std::uint64_t seed) {
    std::mt19937_64 rng(seed);
    std::vector<std::array<std::byte, 20>> keys(n);
    for (auto &k : keys) {
        k = key_of(rng() % rows);
    }
    return keys;
}

static int read(const std::string &dir, std::uint64_t rows, std::uint64_t reads, int rounds) {
    f::DiskFolders folders;
    auto folder = open_folder(folders, dir);
    auto space = Space::open(folder, spec());
    auto base = std::make_shared<Base>(space, g::HeapLock::Name{});
    Storage storage(base);
    const auto keys = pick_keys(rows, reads, 42);
    std::uint64_t sink = 0;
    {
        const auto view = storage.latest();
        for (const auto &k : keys) {
            sink += view.get(k)->size();
        }
    }
    std::vector<double> shared, fresh;
    for (int r = 0; r < rounds; ++r) {
        {
            const auto view = storage.latest();
            const auto ts = clk::now();
            for (const auto &k : keys) {
                const auto got = view.get(k);
                if (!got) {
                    std::printf("MISSING\n");
                    return 3;
                }
                sink += static_cast<std::uint64_t>((*got)[0]);
            }
            shared.push_back(us(clk::now() - ts) / reads);
        }
        {
            const auto n = reads / 2;
            const auto ts = clk::now();
            for (std::uint64_t i = 0; i < n; ++i) {
                const auto view = storage.latest();
                sink += view.get(keys[i])->size();
            }
            fresh.push_back(us(clk::now() - ts) / n);
        }
    }
    std::printf("read: variant A=%d B=%d C=%d checked=%d rows=%llu get_one_view_us=%.3f "
                "(min %.3f) latest_plus_get_us=%.3f (min %.3f) sink=%llu\n",
                QSR_A, QSR_B, QSR_C, kCheck == g::Checking::checked ? 1 : 0,
                (unsigned long long)rows, median(shared),
                *std::min_element(shared.begin(), shared.end()), median(fresh),
                *std::min_element(fresh.begin(), fresh.end()), (unsigned long long)(sink & 1));
    reset_counters();
    {
        const auto view = storage.latest();
        const auto n = std::min<std::uint64_t>(reads, 2000);
        for (std::uint64_t i = 0; i < n; ++i) {
            sink += view.get(keys[i])->size();
        }
        dump_counters("reader-get", static_cast<double>(n));
    }
    return 0;
}

static int write(const std::string &dir, std::uint64_t rows, std::uint64_t commits) {
    f::DiskFolders folders;
    auto folder = open_folder(folders, dir);
    auto space = Space::open(folder, spec(), m::Access::writer);
    {
        const auto snapshot = g::Snapshot<Space>::latest(space);
        const auto start = snapshot.allocation_mark();
        space.refresh_seals(start);
        const auto last = static_cast<std::uint16_t>(b::NumberAccess::raw(start.segment()) +
                                                     1 + commits * 20000 / (4u << 20));
        space.prepare_through(m::SegmentNumber::at(last));
    }
    auto base = std::make_shared<Base>(space, g::HeapLock::Name{});
    Storage storage(base);
    const auto keys = pick_keys(rows, commits, 7);
    std::vector<double> tb, tp, tc;
    std::uint64_t phase[3][qsr::count_] = {};
    auto take = [&](int ph) {
        for (int q = 0; q < qsr::count_; ++q) {
            phase[ph][q] += qsr::counters[q];
            qsr::counters[q] = 0;
        }
    };
    // warm-up commit (first touch of segments in this writer context)
    {
        auto w = storage.begin();
        std::array<std::byte, 8> v{};
        v[0] = std::byte{1};
        w->put(keys[0], v);
        w->commit();
    }
    reset_counters();
    for (std::uint64_t i = 0; i < commits; ++i) {
        std::array<std::byte, 8> v{};
        const auto stamp = i + 2;
        std::memcpy(v.data(), &stamp, 8);
        const auto t0 = clk::now();
        auto w = storage.begin();
        const auto t1 = clk::now();
        take(0);
        w->put(keys[i], v);
        const auto t2 = clk::now();
        take(1);
        w->commit();
        const auto t3 = clk::now();
        take(2);
        tb.push_back(us(t1 - t0));
        tp.push_back(us(t2 - t1));
        tc.push_back(us(t3 - t2));
    }
    // writer-context published reads (the writer store's latest())
    std::vector<double> wr;
    {
        const auto rk = pick_keys(rows, 4000, 42);
        std::uint64_t sink = 0;
        for (int r = 0; r < 3; ++r) {
            const auto view = storage.latest();
            const auto ts = clk::now();
            for (const auto &k : rk) {
                sink += view.get(k)->size();
            }
            wr.push_back(us(clk::now() - ts) / rk.size());
        }
        if (sink == 1) {
            std::printf("?\n");
        }
    }
    std::printf("write: variant A=%d B=%d C=%d checked=%d rows=%llu commits=%llu begin_us=%.1f "
                "put_us=%.1f (p10 %.1f p90 %.1f) commit_us=%.1f (p10 %.1f p90 %.1f) "
                "writer_ctx_get_us=%.3f\n",
                QSR_A, QSR_B, QSR_C, kCheck == g::Checking::checked ? 1 : 0,
                (unsigned long long)rows, (unsigned long long)commits, median(tb), median(tp),
                quantile(tp, 0.1), quantile(tp, 0.9), median(tc), quantile(tc, 0.1),
                quantile(tc, 0.9), median(wr));
#ifdef QSR_COUNT
    const char *names[3] = {"small-begin", "small-put", "small-commit"};
    for (int ph = 0; ph < 3; ++ph) {
        std::printf("  counters/%s:", names[ph]);
        for (int q = 0; q < qsr::count_; ++q) {
            std::printf(" %s=%.1f", qsr::names[q], phase[ph][q] / double(commits));
        }
        std::printf("\n");
    }
#endif
    return 0;
}

int main(int argc, char **argv) {
    if (argc < 4) {
        std::printf("usage: build|read|write <dir> <rows> ...\n");
        return 2;
    }
    const std::string mode = argv[1], dir = argv[2];
    const std::uint64_t rows = std::stoull(argv[3]);
    try {
        if (mode == "build") {
            return build(dir, rows, argc > 4 ? std::stoull(argv[4]) : 500);
        }
        if (mode == "read") {
            return read(dir, rows, argc > 4 ? std::stoull(argv[4]) : 20000,
                        argc > 5 ? std::stoi(argv[5]) : 5);
        }
        if (mode == "write") {
            return write(dir, rows, argc > 4 ? std::stoull(argv[4]) : 200);
        }
    } catch (const std::exception &error) {
        std::printf("ERROR: %s\n", error.what());
        return 1;
    }
    return 2;
}
