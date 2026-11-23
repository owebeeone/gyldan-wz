// Standalone model (no GyldanDB headers) of what BasicDatabase::hydrate_unlocked retains per
// revision today vs. a compact locator catalog. Sizes mirror the measured heap census:
// make_shared<Publication> = 568 B block (Publication 552 B), prior Bytes 89 B, drawn std::set
// node 48 B, outcomes std::map node 88 B, history vector slot 16 B.
// Build: cl /O2 /std:c++latest /EHsc retention_bench.cpp
// Run:   retention_bench.exe today|compact N
#include <windows.h>
#include <psapi.h>

#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <map>
#include <memory>
#include <mutex>
#include <optional>
#include <random>
#include <set>
#include <string>
#include <vector>

struct Uuid {
    std::array<std::uint8_t, 16> b{};
    friend auto operator<=>(const Uuid &, const Uuid &) = default;
};
struct Ctx { int x = 0; };
struct Pin { int y = 0; };

// SegmentPtr-like: context pointer + word (16 B)
struct SPtr { void *ctx = nullptr; std::uint64_t word = 0; };
struct Snapshot {                       // 328 B in the real type
    std::shared_ptr<Pin> pin;           // 16
    SPtr descriptor;                    // 16
    std::uint64_t number = 0;           // 8
    std::uint64_t mark[2]{};            // 16
    SPtr previous;                      // 16
    std::array<SPtr, 16> roots{};       // 256
};
struct TableState { SPtr node; std::uint64_t height = 0; std::uint64_t next = 0; };  // 32
struct StorePublished { void *owner; void *base_owner; Snapshot snap; TableState state; };   // 376
struct View {                           // 416 B
    std::shared_ptr<Ctx> context;
    StorePublished view;
    std::uint64_t root;
    SPtr anchor;
};
struct Layer { Uuid handle; std::uint64_t change; View storage; };
struct PropertyRef { Uuid concept_id; std::string name; std::uint64_t pad[5]; };
struct Publication {
    View storage;
    std::uint64_t change;
    std::vector<Layer> base;
    std::vector<Uuid> creations;
    std::vector<PropertyRef> touched;
    std::optional<Uuid> attempt;
    std::vector<std::uint8_t> prior;
    bool lazy_history = true;
};
struct Outcome { int kind; std::optional<std::uint64_t> change; };

// Compact: everything needed to rebuild the identical View without re-reading storage.
#pragma pack(push, 1)
struct Locator {                        // 48 B
    std::uint64_t change;
    std::uint64_t node_word;            // TableState radix root word
    std::uint64_t next;                 // TableState next id
    std::uint64_t model;                // RootRef object id
    std::uint64_t anchor_word;          // AnchorRef word
    std::uint32_t base_index;           // dedup table of base-layer vectors (none for root unit)
    std::uint8_t height;
    std::uint8_t flags;                 // has attempt, numbered, batch-snapshot selector bits...
    std::uint16_t batch;                // index of the shared per-hydrate snapshot
};
struct AttemptEntry { Uuid attempt; std::uint32_t index; };   // 20 B
#pragma pack(pop)
static_assert(sizeof(Locator) == 48);
static_assert(sizeof(AttemptEntry) == 20);
static_assert(sizeof(View) == 416);
static_assert(sizeof(Publication) == 552);

static std::size_t private_bytes() {
    PROCESS_MEMORY_COUNTERS_EX pmc{};
    pmc.cb = sizeof(pmc);
    GetProcessMemoryInfo(GetCurrentProcess(), reinterpret_cast<PROCESS_MEMORY_COUNTERS *>(&pmc),
                         sizeof(pmc));
    return pmc.PrivateUsage;
}

int main(int argc, char **argv) {
    const std::string mode = argc > 1 ? argv[1] : "today";
    const std::size_t n = argc > 2 ? std::strtoull(argv[2], nullptr, 10) : 100000;
    std::mt19937_64 rng(7);
    std::vector<Uuid> attempts(n);
    for (auto &u : attempts) {
        const auto a = rng(), b = rng();
        std::memcpy(u.b.data(), &a, 8);
        std::memcpy(u.b.data() + 8, &b, 8);
    }
    const Uuid unit{};
    View latest{};
    latest.context = std::make_shared<Ctx>();
    latest.view.snap.pin = std::make_shared<Pin>();
    std::mutex sources;
    std::vector<std::uint8_t> decoded_prior(89, 7);

    // Retained containers (both modes keep them alive until the end).
    std::vector<std::shared_ptr<const Publication>> history;
    std::set<Uuid> drawn;
    std::map<std::pair<Uuid, Uuid>, Outcome> outcomes;
    std::vector<Locator> locators;
    std::vector<AttemptEntry> index;

    const auto m0 = private_bytes();
    const auto t0 = std::chrono::steady_clock::now();
    if (mode == "today") {
        for (std::size_t i = 0; i < n; ++i) {
            View v = latest;  // previous() builds a View sharing the latest snapshot
            v.view.state.next = i;
            v.anchor.word = i * 64;
            auto prior = decoded_prior;  // decode allocates the 89-B prior (moved into Publication)
            auto p = std::make_shared<Publication>(
                Publication{v, i + 1, {}, {}, {}, attempts[i], std::move(prior), true});
            history.push_back(p);
            {
                std::lock_guard lock(sources);
                drawn.insert(*p->attempt);
            }
            outcomes.insert_or_assign({unit, *p->attempt}, Outcome{1, p->change});
        }
    } else {
        locators.reserve(n);  // hydrate knows the batch size before the build loop
        index.reserve(n);
        for (std::size_t i = 0; i < n; ++i) {
            View v = latest;
            v.view.state.next = i;
            v.anchor.word = i * 64;
            auto prior = decoded_prior;  // still decoded (and dropped): conservative
            Locator l{i + 1, v.view.state.node.word, v.view.state.next, v.root, v.anchor.word,
                      0, 0, 1, 0};
            locators.push_back(l);
            index.push_back({attempts[i], static_cast<std::uint32_t>(i)});
        }
        std::sort(index.begin(), index.end(),
                  [](const AttemptEntry &a, const AttemptEntry &b) { return a.attempt < b.attempt; });
    }
    const auto t1 = std::chrono::steady_clock::now();
    const auto m1 = private_bytes();

    // at(version) materialization cost: today copies the Publication's View into a Layer
    // vector; compact rebuilds the same View from the locator and the shared batch snapshot.
    std::uniform_int_distribution<std::size_t> pick(0, n - 1);
    constexpr int reps = 200000;
    std::uint64_t sink = 0;
    const auto a0 = std::chrono::steady_clock::now();
    for (int r = 0; r < reps; ++r) {
        const auto i = pick(rng);
        std::vector<Layer> layers;
        if (mode == "today") {
            const auto point = history[i];  // checkpoint_unlocked returns shared_ptr copy
            layers.push_back({unit, point->change, point->storage});
        } else {
            const auto &l = locators[i];
            View v{latest.context, latest.view, l.model, {latest.anchor.ctx, l.anchor_word}};
            v.view.state.node.word = l.node_word;
            v.view.state.height = l.height;
            v.view.state.next = l.next;
            layers.push_back({unit, l.change, std::move(v)});
        }
        sink += layers.front().storage.view.state.next;
    }
    const auto a1 = std::chrono::steady_clock::now();

    // Outcome / drawn lookup cost.
    const auto o0 = std::chrono::steady_clock::now();
    for (int r = 0; r < reps; ++r) {
        const auto &u = attempts[pick(rng)];
        if (mode == "today") {
            sink += outcomes.find({unit, u})->second.change.value_or(0);
            sink += drawn.contains(u);
        } else {
            const auto it = std::lower_bound(
                index.begin(), index.end(), u,
                [](const AttemptEntry &e, const Uuid &key) { return e.attempt < key; });
            sink += locators[it->index].change;
        }
    }
    const auto o1 = std::chrono::steady_clock::now();
    using ns = std::chrono::duration<double, std::nano>;
    std::printf("{\"mode\":\"%s\",\"n\":%zu,\"build_ns_per_rev\":%.1f,\"private_bytes_per_rev\":%.1f,"
                "\"at_ns\":%.1f,\"outcome_lookup_ns\":%.1f,\"sink\":%llu}\n",
                mode.c_str(), n, ns(t1 - t0).count() / n, double(m1 - m0) / n,
                ns(a1 - a0).count() / reps, ns(o1 - o0).count() / reps,
                static_cast<unsigned long long>(sink % 10));
    return 0;
}
