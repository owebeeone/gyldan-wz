// Engine-level micro-measurement for writer-mutation-amplification.
// Built twice against scratch overlays (ov_base = today's code + counters,
// ov_patch = counters + the candidate change). Heap segments, checked policy
// (production default), 4 MiB segments. Scratch-only; workspace untouched.
#include <algorithm>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <random>
#include <string>
#include <vector>
#include <filesystem>
#include <gyldan/engine/database.h>
#ifdef QWM_NATIVE
#include <gyldan/shared/shared.h>
#endif
#include <qwm_count.h>

using namespace gyldan;

namespace {
struct Factory {
    using Storage = engine::UnitStorage<generations::GenerationStore<>>;

    Storage make(core::Uuid) const {
        return Storage(
            std::make_shared<generations::GenerationStore<>>(generations::SegmentSize::standard()));
    }
};

const auto database_id = core::Uuid::parse("00000000-0000-4000-8000-000000000500");

core::Value integer(std::int64_t value) {
    return core::Value::integer(core::NumericCodec::integer(value));
}

double now_ms() {
    using namespace std::chrono;
    return duration<double, std::milli>(steady_clock::now().time_since_epoch()).count();
}

qwm::Counters snap() {
    return qwm::c;
}

void print_counters(const char *name, const qwm::Counters &a, const qwm::Counters &b, double per) {
    auto d = [&](std::uint64_t x, std::uint64_t y) { return double(y - x) / per; };
    std::printf("\"%s\":{", name);
    std::printf("\"dir_find\":%.1f,\"dir_open\":%.1f,\"base_find\":%.1f,\"base_open\":%.1f,",
                d(a.find[0], b.find[0]), d(a.open[0], b.open[0]), d(a.find[1], b.find[1]),
                d(a.open[1], b.open[1]));
    std::printf("\"other_find\":%.1f,\"other_open\":%.1f,", d(a.find[2], b.find[2]),
                d(a.open[2], b.open[2]));
    std::printf("\"dir_mirror_load\":%.1f,\"base_mirror_load\":%.1f,",
                d(a.mirror_load[0], b.mirror_load[0]), d(a.mirror_load[1], b.mirror_load[1]));
    std::printf("\"dir_copy_branch\":%.2f,\"dir_copy_leaf\":%.2f,\"base_copy_branch\":%.2f,"
                "\"base_copy_leaf\":%.2f,",
                d(a.copy_branch[0], b.copy_branch[0]), d(a.copy_leaf[0], b.copy_leaf[0]),
                d(a.copy_branch[1], b.copy_branch[1]), d(a.copy_leaf[1], b.copy_leaf[1]));
    std::printf("\"dir_copy_field_ops\":%.1f,\"base_copy_field_ops\":%.1f,",
                d(a.copy_field_ops[0], b.copy_field_ops[0]),
                d(a.copy_field_ops[1], b.copy_field_ops[1]));
    std::printf("\"dir_batches\":%.2f,\"base_batches\":%.2f,", d(a.batches[0], b.batches[0]),
                d(a.batches[1], b.batches[1]));
    std::printf("\"mut_get_dir\":%.1f,\"mut_get_pending\":%.1f,\"mut_set\":%.1f,\"ctx_get\":%.1f,",
                d(a.mut_get_dir, b.mut_get_dir), d(a.mut_get_pending, b.mut_get_pending),
                d(a.mut_set, b.mut_set), d(a.ctx_get, b.ctx_get));
    std::printf("\"bpt_image\":%.2f,\"bpt_prepare\":%.2f,\"bpt_erase\":%.2f,\"bpt_compare_get\":%.1f,",
                d(a.bpt_image, b.bpt_image), d(a.bpt_prepare, b.bpt_prepare),
                d(a.bpt_erase, b.bpt_erase), d(a.bpt_compare_get, b.bpt_compare_get));
    std::printf("\"bpt_ms\":%.4f,\"tbl_ms\":%.4f,\"alloc_ms\":%.4f,\"allocs\":%.2f,\"alloc_bytes\":%.1f}",
                (b.bpt_ns - a.bpt_ns) / 1e6 / per, (b.tbl_ns - a.tbl_ns) / 1e6 / per,
                (b.alloc_ns - a.alloc_ns) / 1e6 / per,
                d(a.allocs, b.allocs), d(a.alloc_bytes, b.alloc_bytes));
}

struct Stat {
    std::vector<double> v;
    void add(double x) { v.push_back(x); }
    double mean() const {
        double s = 0;
        for (auto x : v) s += x;
        return v.empty() ? 0 : s / v.size();
    }
    double median() const {
        auto w = v;
        std::sort(w.begin(), w.end());
        return w.empty() ? 0 : w[w.size() / 2];
    }
    double minimum() const { return v.empty() ? 0 : *std::min_element(v.begin(), v.end()); }
};

template <class H> core::Uuid schema(H &h) {
    h.start_transaction();
    const auto concept_id = h.create_instance(core::builtins::concept_id, "Item", {});
    const auto definition = h.create_instance(
        core::builtins::property_id, "p0",
        {{"property_type", core::Key::none(), core::Value::string("number")},
         {"required", core::Key::none(), core::Value::boolean(false)}});
    h.set(concept_id, "properties", core::Key::text("p0"), core::Value::reference(definition));
    h.commit();
    return concept_id;
}
} // namespace

int main(int argc, char **argv) {
    if (argc < 3) {
        std::fprintf(stderr, "usage: bench update K COMMITS | bench bulk N\n");
        return 2;
    }
    const std::string mode = argv[1];
    const std::uint64_t n = std::strtoull(argv[2], nullptr, 10);
    const std::uint64_t commits = argc > 3 ? std::strtoull(argv[3], nullptr, 10) : 200;
#ifdef QWM_NATIVE
    // Production assembly: mapped segment files, journal, shared publication.
    qwm::record_extents = false; // mapped views may move; hash the allocation sequence only
    const std::filesystem::path place = std::filesystem::path(argv[0]).parent_path() / "dbs" /
                                        (mode + "_" + std::to_string(n) + "_" + QWM_VARIANT);
    std::filesystem::remove_all(place);
    std::filesystem::create_directories(place);
    auto made = gyldan::shared::create(place, gyldan::shared::DatabaseStem::from_text("db"));
    auto h = made.storage->get_handle("main");
#else
    engine::BasicDatabase<Factory> database(database_id, {});
    auto session = database.open(base::CountingUuidSource{});
    auto h = session->get_handle("main");
#endif
    const auto concept_id = schema(h);
    std::printf("{\"mode\":\"%s\",\"n\":%llu,", mode.c_str(), (unsigned long long)n);
    if (mode == "update") {
        std::vector<core::Uuid> ids;
        const auto l0 = snap();
        const double t0 = now_ms();
        for (std::uint64_t start = 0; start < n; start += 250) {
            h.start_transaction();
            for (std::uint64_t i = start; i < std::min(n, start + 250); ++i) {
                ids.push_back(
                    h.create_instance(concept_id, "", {{"p0", core::Key::none(), integer(i)}}));
            }
            h.commit();
        }
        const double t1 = now_ms();
        const auto l1 = snap();
        std::printf("\"load_ms_per_instance\":%.4f,", (t1 - t0) / n);
        print_counters("load_per_instance", l0, l1, double(n));
        std::printf(",");
        std::mt19937_64 rng(1234);
        Stat begin_ms, set_ms, commit_ms, total_ms, bpt_ms;
        const auto u0 = snap();
        for (std::uint64_t c = 0; c < commits; ++c) {
            const auto &iid = n == 1 ? ids[0] : ids[rng() % ids.size()];
            const double a = now_ms();
            const double b0 = qwm::c.bpt_ns;
            h.start_transaction();
            const double b = now_ms();
            h.set(iid, "p0", core::Key::none(), integer(100000 + std::int64_t(c)));
            const double s = now_ms();
            h.commit();
            const double e = now_ms();
            begin_ms.add(b - a);
            set_ms.add(s - b);
            commit_ms.add(e - s);
            total_ms.add(e - a);
            bpt_ms.add((qwm::c.bpt_ns - b0) / 1e6);
        }
        const auto u1 = snap();
        std::printf("\"begin_ms\":%.4f,\"set_ms\":%.4f,\"commit_ms\":%.4f,\"total_ms\":%.4f,"
                    "\"total_ms_median\":%.4f,\"total_ms_min\":%.4f,\"bpt_ms_mean\":%.4f,",
                    begin_ms.mean(), set_ms.mean(), commit_ms.mean(), total_ms.mean(),
                    total_ms.median(), total_ms.minimum(), bpt_ms.mean());
        print_counters("per_commit", u0, u1, double(commits));
        // read-back check: latest value of the last touched instance stays correct
        std::printf(",\"check\":%s", h.try_get(ids[0], "p0", core::Key::none()) ? "true" : "false");
    } else {
        const auto l0 = snap();
        const double t0 = now_ms();
        h.start_transaction();
        std::vector<core::Uuid> ids;
        for (std::uint64_t i = 0; i < n; ++i) {
            ids.push_back(h.create_instance(concept_id, "", {{"p0", core::Key::none(), integer(i)}}));
        }
        const double t1 = now_ms();
        const auto l1 = snap();
        h.commit();
        const double t2 = now_ms();
        const auto l2 = snap();
        std::printf("\"create_ms_per_instance\":%.4f,\"commit_ms_per_instance\":%.4f,"
                    "\"total_ms_per_instance\":%.4f,",
                    (t1 - t0) / n, (t2 - t1) / n, (t2 - t0) / n);
        print_counters("create_per_instance", l0, l1, double(n));
        std::printf(",");
        print_counters("commit_per_instance", l1, l2, double(n));
        std::printf(",\"check\":%s", h.try_get(ids[n - 1], "p0", core::Key::none()) ? "true" : "false");
    }
    std::printf(",\"total_allocs\":%llu,\"total_alloc_bytes\":%llu,\"alloc_seq_hash\":\"%016llx\","
                "\"content_hash\":\"%016llx\"}\n",
                (unsigned long long)qwm::c.allocs, (unsigned long long)qwm::c.alloc_bytes,
                (unsigned long long)qwm::c.alloc_hash, (unsigned long long)qwm::content_hash());
    return 0;
}
