// quant-stored-ref-fast-path: engine-level micro-measurement over the REAL headers.
// UnitStorage<GenerationStore<SegmentFiles<>>> on real mapped 4 MiB segment files.
// Built twice from the same source: against the unmodified workspace headers
// ("before") and with scratch overlay headers first on the include path ("after",
// QSR_A/QSR_B/QSR_C select candidate parts). Nothing in the workspace is touched.
#include <gyldan/qsr_count.h>
#include <gyldan/mapped/mapped.h>
#include <gyldan/engine/storage.h>

#include <algorithm>
#include <chrono>
#include <cstdio>
#include <cstring>
#include <filesystem>
#include <memory>
#include <optional>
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

// 20-byte keys: 4-byte prefix + 16 pseudo-random bytes (UUID-like), like engine rows.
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

static void reset_counters() {
    for (auto &v : qsr::counters) {
        v = 0;
    }
}

int main(int argc, char **argv) {
    const std::uint64_t rows = argc > 1 ? std::stoull(argv[1]) : 7000;
    const std::uint64_t batch = argc > 2 ? std::stoull(argv[2]) : 500;
    const std::uint64_t reads = argc > 3 ? std::stoull(argv[3]) : 20000;
    const std::uint64_t small = argc > 4 ? std::stoull(argv[4]) : 200;
    const std::string where = argc > 5 ? argv[5] : "dbs";
    const int rounds = argc > 6 ? std::stoi(argv[6]) : 5;

    const auto path = std::filesystem::path(where) /
                      ("qsr-" + std::to_string(rows) + "-" + f::SystemUuidSource{}.next().text());
    std::filesystem::create_directories(path);
    std::printf("variant A=%d B=%d C=%d checked=%d rows=%llu batch=%llu reads=%llu small=%llu\n",
                QSR_A, QSR_B, QSR_C, kCheck == g::Checking::checked ? 1 : 0,
                (unsigned long long)rows, (unsigned long long)batch, (unsigned long long)reads,
                (unsigned long long)small);
    int status = 0;
    {
        f::DiskFolders folders;
        auto folder = folders.open(f::FolderPath::from_native(path));
        auto space = Space::create_unit(folder, spec());
        space.record_boot();
        // Pre-prepare segments: ~1.1 KB/row in batches plus history; generous.
        const auto segments = static_cast<std::uint16_t>(4 + (rows * 1400 + small * 16000) / (4u << 20));
        space.prepare_through(m::SegmentNumber::at(segments));
        auto base = std::make_shared<Base>(space, g::HeapLock::Name{});
        Storage storage(base);

        const std::array<std::byte, 8> value0{};
        // ---- populate
        const auto t0 = clk::now();
        double put_us = 0, commit_us = 0;
        for (std::uint64_t i = 0; i < rows;) {
            auto writer = storage.begin();
            const auto tp = clk::now();
            for (std::uint64_t j = 0; j < batch && i < rows; ++j, ++i) {
                const auto k = key_of(i);
                std::array<std::byte, 8> v{};
                std::memcpy(v.data(), &i, 8);
                writer->put(k, v);
            }
            const auto tc = clk::now();
            writer->commit();
            put_us += us(tc - tp);
            commit_us += us(clk::now() - tc);
        }
        std::printf("populate: %.1f ms total, put %.2f us/row, commit %.1f ms/batch\n",
                    us(clk::now() - t0) / 1000, put_us / rows,
                    commit_us / 1000 / ((rows + batch - 1) / batch));
        // durable seals for every segment the allocator moved past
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
        std::printf("mark: segment %u next_free %llu; seals written %d\n",
                    (unsigned)b::NumberAccess::raw(mark.segment()),
                    (unsigned long long)b::NumberAccess::raw(mark.next_free()), sealed);

        std::mt19937_64 rng(42);
        std::vector<std::uint64_t> pick(reads);
        for (auto &p : pick) {
            p = rng() % rows;
        }
        std::vector<std::array<std::byte, 20>> keys(reads);
        for (std::uint64_t i = 0; i < reads; ++i) {
            keys[i] = key_of(pick[i]);
        }

        auto run_reads = [&](const Storage &st, const char *label) {
            std::vector<double> shared, fresh;
            std::uint64_t sink = 0;
            {   // warm-up: admit segments, warm AllocationIndex
                const auto view = st.latest();
                for (std::uint64_t i = 0; i < std::min<std::uint64_t>(reads, 4000); ++i) {
                    const auto got = view.get(keys[i]);
                    sink += got ? got->size() : 0;
                }
            }
            for (int r = 0; r < rounds; ++r) {
                const auto view = st.latest();
                const auto ts = clk::now();
                for (std::uint64_t i = 0; i < reads; ++i) {
                    const auto got = view.get(keys[i]);
                    if (!got) {
                        std::printf("MISSING key %llu\n", (unsigned long long)pick[i]);
                        std::exit(3);
                    }
                    sink += static_cast<std::uint64_t>((*got)[0]);
                }
                shared.push_back(us(clk::now() - ts) / reads);
                const auto tf = clk::now();
                const auto n = reads / 4;
                for (std::uint64_t i = 0; i < n; ++i) {
                    const auto v2 = st.latest();
                    const auto got = v2.get(keys[i]);
                    sink += got ? got->size() : 0;
                }
                fresh.push_back(us(clk::now() - tf) / n);
            }
            std::sort(shared.begin(), shared.end());
            std::sort(fresh.begin(), fresh.end());
            std::printf("reads[%s]: get on one view %.3f us (min %.3f max %.3f); latest()+get "
                        "%.3f us (min %.3f) sink=%llu\n",
                        label, shared[shared.size() / 2], shared.front(), shared.back(),
                        fresh[fresh.size() / 2], fresh.front(), (unsigned long long)(sink & 1));
            reset_counters();
            {
                const auto view = st.latest();
                const std::uint64_t n = std::min<std::uint64_t>(reads, 2000);
                for (std::uint64_t i = 0; i < n; ++i) {
                    sink += view.get(keys[i])->size();
                }
                dump_counters(label, static_cast<double>(n));
            }
            reset_counters();
            {
                const std::uint64_t n = std::min<std::uint64_t>(reads, 2000);
                for (std::uint64_t i = 0; i < n; ++i) {
                    const auto v2 = st.latest();
                    sink += v2.get(keys[i])->size();
                }
                dump_counters((std::string(label) + "+latest").c_str(), static_cast<double>(n));
            }
        };

        run_reads(storage, "writer-ctx");

        // ---- reader context, like NativeUnitStorage's reader_space
        {
            auto reader_space = Space::open(folder, spec());
            auto reader_base = std::make_shared<Base>(reader_space, g::HeapLock::Name{});
            Storage reader(reader_base);
            run_reads(reader, "reader-ctx");
        }

        // ---- small commits: one existing key's 8-byte value changes
        {
            std::vector<double> begin_t, put_t, commit_t;
            std::uint64_t phase_counts[3][qsr::count_] = {};
            auto take = [&](int phase) {
                for (int q = 0; q < qsr::count_; ++q) {
                    phase_counts[phase][q] += qsr::counters[q];
                    qsr::counters[q] = 0;
                }
            };
            reset_counters();
            for (std::uint64_t i = 0; i < small; ++i) {
                const auto k = key_of(pick[i % reads]);
                std::array<std::byte, 8> v{};
                const auto stamp = i + 1;
                std::memcpy(v.data(), &stamp, 8);
                const auto tb = clk::now();
                auto writer = storage.begin();
                const auto tp = clk::now();
                take(0);
                writer->put(k, v);
                const auto tc = clk::now();
                take(1);
                writer->commit();
                const auto te = clk::now();
                take(2);
                begin_t.push_back(us(tp - tb));
                put_t.push_back(us(tc - tp));
                commit_t.push_back(us(te - tc));
            }
            auto med = [](std::vector<double> &x, double q) {
                std::sort(x.begin(), x.end());
                return x[static_cast<std::size_t>(q * (x.size() - 1))];
            };
            std::printf("small-commit: begin median %.1f us; put median %.1f us (p10 %.1f p90 %.1f); "
                        "commit median %.1f us (p10 %.1f p90 %.1f)\n",
                        med(begin_t, 0.5), med(put_t, 0.5), med(put_t, 0.1), med(put_t, 0.9),
                        med(commit_t, 0.5), med(commit_t, 0.1), med(commit_t, 0.9));
#ifdef QSR_COUNT
            const char *phase_names[3] = {"small-begin", "small-put", "small-commit"};
            for (int ph = 0; ph < 3; ++ph) {
                std::printf("  counters/%s:", phase_names[ph]);
                for (int q = 0; q < qsr::count_; ++q) {
                    std::printf(" %s=%.1f", qsr::names[q], phase_counts[ph][q] / double(small));
                }
                std::printf("\n");
            }
#endif
            // verify the last write is readable
            const auto last = storage.latest().get(key_of(pick[(small - 1) % reads]));
            std::uint64_t got = 0;
            std::memcpy(&got, last->data(), 8);
            if (got == 0) {
                std::printf("VERIFY FAILED\n");
                status = 4;
            }
        }
    }
    std::error_code ec;
    std::filesystem::remove_all(path, ec);
    return status;
}
