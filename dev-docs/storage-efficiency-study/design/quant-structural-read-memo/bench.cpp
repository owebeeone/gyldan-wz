// quant-structural-read-memo: engine-storage micro-measurement over the REAL headers.
// UnitStorage<GenerationStore<SegmentFiles<>>> on real mapped 4 MiB segment files,
// Checking::checked by default (production default). Built from the same source
// against the unmodified workspace headers ("before") and with the scratch overlay
// first on the include path (SRM_* select prototype parts). Workspace untouched.
#include <gyldan/srm_count.h>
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
#ifdef SRM_UNCHECKED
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
    return {{c::DatabaseStem::from_text("srm"),
             {c::DatabaseId::from_uuid(uuid(21)), c::UnitId::from_uuid(uuid(21)), {}}},
            c::WorkingSetId::from_uuid(uuid(22)),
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

// 16-byte interned keys (instance UUIDs in the engine's InternForward tree).
static std::array<std::byte, 16> intern_of(std::uint64_t i) {
    std::array<std::byte, 16> k{};
    const auto a = mix(i ^ 0xabcdef), bb = mix(i ^ 0x123456789);
    std::memcpy(k.data(), &a, 8);
    std::memcpy(k.data() + 8, &bb, 8);
    return k;
}

static double us(clk::duration d) {
    return std::chrono::duration<double, std::micro>(d).count();
}

static void reset_counters() {
    for (auto &v : srm::counters) {
        v = 0;
    }
}

static void dump_counters(const char *label, double divisor) {
#ifdef SRM_COUNT
    std::printf("  counters/%s:", label);
    for (int i = 0; i < srm::count_; ++i) {
        std::printf(" %s=%.2f", srm::names[i], srm::counters[i] / divisor);
    }
    std::printf("\n");
#else
    (void)label;
    (void)divisor;
#endif
    reset_counters();
}

static double median(std::vector<double> x) {
    std::sort(x.begin(), x.end());
    return x[x.size() / 2];
}

static double quant(std::vector<double> x, double q) {
    std::sort(x.begin(), x.end());
    return x[static_cast<std::size_t>(q * (x.size() - 1))];
}

int main(int argc, char **argv) {
    const std::uint64_t rows = argc > 1 ? std::stoull(argv[1]) : 7000;
    const std::uint64_t batch = argc > 2 ? std::stoull(argv[2]) : 500;
    const std::uint64_t reads = argc > 3 ? std::stoull(argv[3]) : 20000;
    const std::uint64_t small = argc > 4 ? std::stoull(argv[4]) : 200;
    const std::string where = argc > 5 ? argv[5] : "dbs";
    const int rounds = argc > 6 ? std::stoi(argv[6]) : 5;
    const std::uint64_t intern_every = 3; // ~1 intern per 3 index rows (engine: 1 UUID per instance)

    const auto path = std::filesystem::path(where) /
                      ("srm-" + std::to_string(rows) + "-" + f::SystemUuidSource{}.next().text());
    std::filesystem::create_directories(path);
    std::printf("variant LEAF=%d NODE=%d ROOT=%d WRITER=%d ways=%d/%d checked=%d rows=%llu "
                "batch=%llu reads=%llu small=%llu\n",
                SRM_LEAF, SRM_NODE, SRM_ROOT, SRM_WRITER, SRM_LEAF_WAYS, SRM_NODE_WAYS,
                kCheck == g::Checking::checked ? 1 : 0, (unsigned long long)rows,
                (unsigned long long)batch, (unsigned long long)reads, (unsigned long long)small);
#if SRM_LEAF || SRM_NODE || SRM_ROOT
    std::printf("memo bytes per View: %zu (binding part %zu)\n", sizeof(Storage::View::Memo),
                sizeof(decltype(Storage::View::Memo::binding)));
#endif
    int status = 0;
    {
        f::DiskFolders folders;
        auto folder = folders.open(f::FolderPath::from_native(path));
        auto space = Space::create_unit(folder, spec());
        space.record_boot();
        const auto segments =
            static_cast<std::uint16_t>(4 + (rows * 4000 + small * 40000) / (4u << 20));
        space.prepare_through(m::SegmentNumber::at(segments));
        auto base = std::make_shared<Base>(space, g::HeapLock::Name{});
        Storage storage(base);

        // ---- populate (bulk: batches of `batch` rows per transaction)
        std::vector<std::uint64_t> intern_ids;
        const auto t0 = clk::now();
        double put_us = 0, intern_us = 0, commit_us = 0;
        std::uint64_t interns = 0;
        reset_counters();
        for (std::uint64_t i = 0; i < rows;) {
            auto writer = storage.begin();
            for (std::uint64_t j = 0; j < batch && i < rows; ++j, ++i) {
                const auto k = key_of(i);
                std::array<std::byte, 8> v{};
                std::memcpy(v.data(), &i, 8);
                const auto tp = clk::now();
                writer->put(k, v);
                const auto ti = clk::now();
                put_us += us(ti - tp);
                if (i % intern_every == 0) {
                    const auto u = intern_of(i);
                    const auto id = writer->intern(u);
                    intern_us += us(clk::now() - ti);
                    intern_ids.push_back(e::InternIdCodec::to_external(id));
                    ++interns;
                }
            }
            const auto tc = clk::now();
            writer->commit();
            commit_us += us(clk::now() - tc);
        }
        std::printf("populate: %.1f ms total, put %.2f us/row, intern %.2f us/each, commit %.2f "
                    "ms/batch\n",
                    us(clk::now() - t0) / 1000, put_us / rows, intern_us / interns,
                    commit_us / 1000 / ((rows + batch - 1) / batch));
        dump_counters("populate-per-row(put+intern share)", double(rows));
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
        std::vector<std::array<std::byte, 16>> ukeys(reads);
        std::vector<std::uint64_t> uids(reads);
        for (std::uint64_t i = 0; i < reads; ++i) {
            const auto n = rng() % intern_ids.size();
            ukeys[i] = intern_of(n * intern_every);
            uids[i] = intern_ids[n];
        }

        auto run_reads = [&](const Storage &st, const char *label) {
            std::vector<double> shared, fresh, hot, fi, ir, scan;
            std::uint64_t sink = 0;
            for (int r = 0; r < rounds; ++r) {
                {   // one View reused for all gets (ModelView layer / checkpoint point)
                    const auto view = st.latest();
                    const auto ts = clk::now();
                    for (std::uint64_t i = 0; i < reads; ++i) {
                        const auto got = view.get(keys[i]);
                        if (!got) {
                            std::printf("MISSING key %llu\n", (unsigned long long)pick[i]);
                            std::exit(3);
                        }
                        std::uint64_t v = 0;
                        std::memcpy(&v, got->data(), 8);
                        sink += v;
                    }
                    shared.push_back(us(clk::now() - ts) / reads);
                    const auto th = clk::now();
                    for (std::uint64_t i = 0; i < reads / 4; ++i) {
                        sink += view.get(keys[0])->size();
                    }
                    hot.push_back(us(clk::now() - th) / (reads / 4));
                    const auto tf = clk::now();
                    for (std::uint64_t i = 0; i < reads; ++i) {
                        const auto found = view.find_intern(ukeys[i]);
                        if (!found || e::InternIdCodec::to_external(*found) != uids[i]) {
                            std::printf("INTERN MISMATCH %llu\n", (unsigned long long)i);
                            std::exit(5);
                        }
                        sink += uids[i];
                    }
                    fi.push_back(us(clk::now() - tf) / reads);
                    const auto tr = clk::now();
                    for (std::uint64_t i = 0; i < reads; ++i) {
                        const auto bytes =
                            view.interned(e::InternIdCodec::from_external(uids[i]));
                        if (bytes.size() != 16 || std::memcmp(bytes.data(), ukeys[i].data(), 16)) {
                            std::printf("INTERNED MISMATCH %llu\n", (unsigned long long)i);
                            std::exit(6);
                        }
                        sink += static_cast<std::uint64_t>(bytes[3]);
                    }
                    ir.push_back(us(clk::now() - tr) / reads);
                    const auto tsc = clk::now();
                    std::uint64_t seen = 0;
                    const std::array<std::byte, 4> prefix{std::byte{'5'}, std::byte{'/'},
                                                          std::byte{'q'}, std::byte{'/'}};
                    view.for_prefix(prefix, [&](auto key, auto value) {
                        std::uint64_t v = 0;
                        std::memcpy(&v, value.data(), 8);
                        sink += v ^ static_cast<std::uint64_t>(key[5]);
                        ++seen;
                    });
                    if (seen != rows) {
                        std::printf("SCAN saw %llu\n", (unsigned long long)seen);
                        std::exit(7);
                    }
                    scan.push_back(us(clk::now() - tsc) / rows);
                }
                const auto tf = clk::now();
                const auto n = reads / 4;
                for (std::uint64_t i = 0; i < n; ++i) {
                    const auto v2 = st.latest();
                    const auto got = v2.get(keys[i]);
                    sink += got ? got->size() : 0;
                }
                fresh.push_back(us(clk::now() - tf) / n);
            }
            std::printf("reads[%s]: get/view %.3f us (min %.3f) | get-hot %.3f | latest()+get "
                        "%.3f (min %.3f) | find_intern %.3f | interned %.3f | scan %.3f us/row | "
                        "sink=%llu\n",
                        label, median(shared), *std::min_element(shared.begin(), shared.end()),
                        median(hot), median(fresh), *std::min_element(fresh.begin(), fresh.end()),
                        median(fi), median(ir), median(scan), (unsigned long long)sink);
            reset_counters();
            {
                const auto view = st.latest();
                const std::uint64_t k = std::min<std::uint64_t>(reads, 2000);
                for (std::uint64_t i = 0; i < k; ++i) {
                    sink += view.get(keys[i])->size();
                }
                reset_counters(); // measure steady state on the same view
                for (std::uint64_t i = 0; i < k; ++i) {
                    sink += view.get(keys[i])->size();
                }
                dump_counters((std::string(label) + "/get-view").c_str(), double(k));
                for (std::uint64_t i = 0; i < k; ++i) {
                    sink += view.find_intern(ukeys[i]).has_value();
                }
                dump_counters((std::string(label) + "/find_intern").c_str(), double(k));
                for (std::uint64_t i = 0; i < k; ++i) {
                    sink += view.interned(e::InternIdCodec::from_external(uids[i])).size();
                }
                dump_counters((std::string(label) + "/interned").c_str(), double(k));
                const std::array<std::byte, 4> prefix{std::byte{'5'}, std::byte{'/'},
                                                      std::byte{'q'}, std::byte{'/'}};
                view.for_prefix(prefix, [&](auto, auto value) { sink += value.size(); });
                dump_counters((std::string(label) + "/scan-row").c_str(), double(rows));
            }
            {
                const std::uint64_t k = std::min<std::uint64_t>(reads, 2000);
                for (std::uint64_t i = 0; i < k; ++i) {
                    const auto v2 = st.latest();
                    sink += v2.get(keys[i])->size();
                }
                dump_counters((std::string(label) + "/latest+get").c_str(), double(k));
            }
            if (sink == 42) {
                std::printf("!");
            }
        };

        run_reads(storage, "writer-ctx");
        {
            auto reader_space = Space::open(folder, spec());
            auto reader_base = std::make_shared<Base>(reader_space, g::HeapLock::Name{});
            Storage reader(reader_base);
            run_reads(reader, "reader-ctx");
        }

        // ---- reads inside an open transaction (writer context, no mutation)
        {
            auto writer = storage.begin();
            std::vector<double> t;
            std::uint64_t sink = 0;
            for (int r = 0; r < rounds; ++r) {
                const auto ts = clk::now();
                for (std::uint64_t i = 0; i < reads / 4; ++i) {
                    const auto got = writer->get(keys[i]);
                    std::uint64_t v = 0;
                    std::memcpy(&v, got->data(), 8);
                    sink += v;
                }
                t.push_back(us(clk::now() - ts) / (reads / 4));
            }
            reset_counters();
            for (std::uint64_t i = 0; i < 2000; ++i) {
                sink += writer->get(keys[i])->size();
            }
            std::printf("txn-reads: writer->get %.3f us sink=%llu\n", median(t),
                        (unsigned long long)sink);
            dump_counters("txn/get", 2000.0);
            writer->abort();
        }

        // ---- small commits: one existing key's 8-byte value changes (assign)
        auto small_commits = [&](const char *label, bool insert) {
            std::vector<double> begin_t, put_t, commit_t;
            double counted = 0;
            reset_counters();
            for (std::uint64_t i = 0; i < small; ++i) {
                const auto k = insert ? key_of(rows + 1000000 + i) : key_of(pick[i % reads]);
                std::array<std::byte, 8> v{};
                const auto stamp = i + 1;
                std::memcpy(v.data(), &stamp, 8);
                const auto tb = clk::now();
                auto writer = storage.begin();
                const auto tp = clk::now();
                writer->put(k, v);
                const auto tc = clk::now();
                writer->commit();
                const auto te = clk::now();
                begin_t.push_back(us(tp - tb));
                put_t.push_back(us(tc - tp));
                commit_t.push_back(us(te - tc));
                counted += 1;
            }
            std::printf("small-%s: begin median %.1f us; put median %.1f us (p10 %.1f p90 %.1f); "
                        "commit median %.1f us\n",
                        label, median(begin_t), median(put_t), quant(put_t, 0.1),
                        quant(put_t, 0.9), median(commit_t));
            dump_counters((std::string("small-") + label + "(begin+put+commit)").c_str(), counted);
            const auto last = storage.latest().get(
                insert ? key_of(rows + 1000000 + small - 1) : key_of(pick[(small - 1) % reads]));
            std::uint64_t got = 0;
            std::memcpy(&got, last->data(), 8);
            if (got != small) {
                std::printf("VERIFY FAILED %s\n", label);
                status = 4;
            }
        };
        small_commits("assign", false);
        small_commits("insert", true);

        // ---- hydration-like walk: every generation's View is created once and read a
        // few times (engine open: UnitMetadata::require + publication, database.h:209-239).
        auto walk = [&](const Storage &st, const char *label) {
            std::vector<double> t;
            std::uint64_t views = 0, sink = 0;
            for (int r = 0; r < 3; ++r) {
                views = 0;
                const auto ts = clk::now();
                std::optional<Storage::View> cur(st.latest());
                for (;;) {
                    for (int j = 0; j < 5; ++j) {
                        const auto got = cur->get(keys[j]);
                        sink += got ? got->size() : 1;
                    }
                    ++views;
                    auto next = cur->previous();
                    if (!next) {
                        break;
                    }
                    cur.reset();
                    cur.emplace(std::move(*next));
                }
                t.push_back(us(clk::now() - ts) / views);
            }
            std::printf("walk[%s]: %llu views, %.2f us/view (5 gets + previous) sink=%llu\n", label,
                        (unsigned long long)views, median(t), (unsigned long long)sink);
            reset_counters();
            {
                std::optional<Storage::View> cur(st.latest());
                std::uint64_t n = 0;
                for (; n < 100; ++n) {
                    for (int j = 0; j < 5; ++j) {
                        sink += cur->get(keys[j]) ? 1 : 0;
                    }
                    auto next = cur->previous();
                    if (!next) {
                        break;
                    }
                    cur.reset();
                    cur.emplace(std::move(*next));
                }
                dump_counters((std::string("walk-") + label + "/view").c_str(), double(n));
            }
        };
        walk(storage, "writer-ctx");
        {
            auto reader_space = Space::open(folder, spec());
            auto reader_base = std::make_shared<Base>(reader_space, g::HeapLock::Name{});
            Storage reader(reader_base);
            walk(reader, "reader-ctx");
        }
    }
    std::error_code ec;
    std::filesystem::remove_all(path, ec);
    return status;
}
