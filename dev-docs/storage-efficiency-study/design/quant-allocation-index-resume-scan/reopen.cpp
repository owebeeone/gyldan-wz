// Engine-level measurement for allocation-index-resume-scan on the production assembly
// (gyldan::shared::create: mapped segment files + journal + shared publication, checked
// policy = default). Built twice against a scratch overlay of allocation_index.h:
//   QAI_RESUME=0  today's find() logic + counters
//   QAI_RESUME=1  + per-index scanned_ high-water mark (the candidate)
// Scratch-only; the workspace is only read.
#include <algorithm>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <filesystem>
#include <random>
#include <string>
#include <vector>
#include <optional>
#include <typeinfo>
#include <exception>
#include <gyldan/engine/database.h>
#include <gyldan/shared/shared.h>
#include <qai_count.h>

using namespace gyldan;

namespace {
core::Value integer(std::int64_t value) {
    return core::Value::integer(core::NumericCodec::integer(value));
}

double now_ms() {
    using namespace std::chrono;
    return duration<double, std::milli>(steady_clock::now().time_since_epoch()).count();
}

struct Acc { // accumulated counter deltas + wall time for one phase
    qai::Counters sum{};
    double wall = 0;
    std::uint64_t n = 0;
};

void add(qai::Counters &s, const qai::Counters &a, const qai::Counters &b) {
#define QAI_F(f) s.f += b.f - a.f;
    QAI_F(ctor) QAI_F(ctor_ns) QAI_F(clear) QAI_F(ext_insert) QAI_F(ext_stores) QAI_F(find)
    QAI_F(hit) QAI_F(oob) QAI_F(miss) QAI_F(miss_sealed) QAI_F(miss_found) QAI_F(miss_null)
    QAI_F(early_null) QAI_F(headers) QAI_F(reparsed) QAI_F(zero_words) QAI_F(scan_stores)
    QAI_F(restores) QAI_F(scan_bytes) QAI_F(skipped_bytes) QAI_F(lowered) QAI_F(miss_ns)
#undef QAI_F
}

void print_acc(const char *name, const Acc &x) {
    const double per = x.n ? double(x.n) : 1.0;
    const auto &s = x.sum;
    std::printf("\"%s\":{\"n\":%llu,\"wall_ms\":%.4f,\"find\":%.2f,\"hit\":%.2f,\"miss\":%.3f,"
                "\"miss_sealed\":%.3f,\"miss_found\":%.3f,\"miss_null\":%.3f,\"early_null\":%.3f,"
                "\"headers\":%.2f,\"reparsed\":%.2f,\"zero_words\":%.2f,\"scan_stores\":%.1f,"
                "\"restores\":%.1f,\"scan_kib\":%.2f,\"skipped_kib\":%.2f,\"miss_ms\":%.4f,"
                "\"ctor\":%.2f,\"ctor_ms\":%.4f,\"clear\":%.2f,\"ext_insert\":%.2f,"
                "\"ext_stores\":%.1f,\"lowered\":%.3f}",
                name, (unsigned long long)x.n, x.wall / per, s.find / per, s.hit / per,
                s.miss / per, s.miss_sealed / per, s.miss_found / per, s.miss_null / per,
                s.early_null / per, s.headers / per, s.reparsed / per, s.zero_words / per,
                s.scan_stores / per, s.restores / per, s.scan_bytes / 1024.0 / per,
                s.skipped_bytes / 1024.0 / per, s.miss_ns / 1e6 / per, s.ctor / per,
                s.ctor_ns / 1e6 / per, s.clear / per, s.ext_insert / per, s.ext_stores / per,
                s.lowered / per);
}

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

FILE *trace_file = nullptr;

void flush_trace(std::uint64_t commit, const char *phase) {
    if (!trace_file) {
        qai::events.clear();
        return;
    }
    for (const auto &e : qai::events) {
        std::fprintf(trace_file,
                     "{\"commit\":%llu,\"phase\":\"%s\",\"seg\":%u,\"sealed\":%u,\"at\":%llu,"
                     "\"start\":%llu,\"stop\":%llu,\"headers\":%llu,\"found\":%u,\"us\":%.2f,"
                     "\"index\":\"%p\"}\n",
                     (unsigned long long)commit, phase, e.segment, e.sealed,
                     (unsigned long long)e.at, (unsigned long long)e.start,
                     (unsigned long long)e.stop, (unsigned long long)e.headers, e.found,
                     e.ns / 1e3, e.index);
    }
    qai::events.clear();
}
} // namespace

static int run(int argc, char **argv) {
    if (argc < 3) {
        std::fprintf(stderr, "usage: bench update K COMMITS [WINDOW] [TRACE_LAST] | bench bulk N\n");
        return 2;
    }
    const std::string mode = argv[1];
    const std::uint64_t n = std::strtoull(argv[2], nullptr, 10);
    const std::uint64_t commits = argc > 3 ? std::strtoull(argv[3], nullptr, 10) : 200;
    const std::uint64_t window = argc > 4 ? std::strtoull(argv[4], nullptr, 10) : 0;
    const std::uint64_t trace_last = argc > 5 ? std::strtoull(argv[5], nullptr, 10) : 0;
    const std::string variant = QAI_RESUME ? "resume" : "base";
    const auto here = std::filesystem::path(argv[0]).parent_path();
    const std::filesystem::path place =
        here / "dbs" /
        (mode + "_" + std::to_string(n) + "_" + std::to_string(commits) + "_" + variant + "_" +
         std::to_string(std::chrono::system_clock::now().time_since_epoch().count()));
    std::filesystem::create_directories(place);
    if (trace_last) {
        const auto tp = here / "results" /
                        ("trace_" + mode + "_" + std::to_string(n) + "_" + variant + ".jsonl");
        trace_file = std::fopen(tp.string().c_str(), "w");
    }
    std::optional<gyldan::shared::OpenedDatabase> made;
    made.emplace(gyldan::shared::create(place, gyldan::shared::DatabaseStem::from_text("db")));
    using HandleT = decltype(made->storage->get_handle("main"));
    std::optional<HandleT> hh;
    hh.emplace(made->storage->get_handle("main"));
    auto &h = *hh;
    const auto concept_id = schema(h);
    std::printf("{\"variant\":\"%s\",\"mode\":\"%s\",\"n\":%llu,\"commits\":%llu,", variant.c_str(),
                mode.c_str(), (unsigned long long)n, (unsigned long long)commits);
    if (mode == "update") {
        std::vector<core::Uuid> ids;
        Acc load;
        {
            const auto a = qai::c;
            const double t0 = now_ms();
            for (std::uint64_t start = 0; start < n; start += 250) {
                h.start_transaction();
                for (std::uint64_t i = start; i < std::min(n, start + 250); ++i) {
                    ids.push_back(h.create_instance(concept_id, "",
                                                    {{"p0", core::Key::none(), integer(i)}}));
                }
                h.commit();
                ++load.n;
            }
            load.wall = now_ms() - t0;
            add(load.sum, a, qai::c);
        }
        print_acc("load_per_batch", load);
        std::printf(",\"windows\":[");
        std::mt19937_64 rng(1234);
        Acc begin, set, commit, total;
        Acc wb, ws, wc;
        bool first_window = true;
        for (std::uint64_t c = 0; c < commits; ++c) {
            const auto &iid = n == 1 ? ids[0] : ids[rng() % ids.size()];
            qai::trace = trace_file && c + trace_last >= commits;
            const auto q0 = qai::c;
            const double a = now_ms();
            h.start_transaction();
            const double b = now_ms();
            const auto q1 = qai::c;
            if (qai::trace) flush_trace(c, "begin");
            const double b2 = now_ms();
            h.set(iid, "p0", core::Key::none(), integer(100000 + std::int64_t(c)));
            const double s = now_ms();
            const auto q2 = qai::c;
            if (qai::trace) flush_trace(c, "set");
            const double s2 = now_ms();
            h.commit();
            const double e = now_ms();
            const auto q3 = qai::c;
            if (qai::trace) flush_trace(c, "commit");
            for (auto *acc : {&begin, &wb}) { add(acc->sum, q0, q1); acc->wall += b - a; ++acc->n; }
            for (auto *acc : {&set, &ws}) { add(acc->sum, q1, q2); acc->wall += s - b2; ++acc->n; }
            for (auto *acc : {&commit, &wc}) { add(acc->sum, q2, q3); acc->wall += e - s2; ++acc->n; }
            add(total.sum, q0, q3);
            total.wall += (b - a) + (s - b2) + (e - s2);
            ++total.n;
            if (window && (c + 1) % window == 0) {
                if (!first_window) std::printf(",");
                first_window = false;
                std::printf("{\"upto\":%llu,", (unsigned long long)(c + 1));
                print_acc("begin", wb);
                std::printf(",");
                print_acc("set", ws);
                std::printf(",");
                print_acc("commit", wc);
                std::printf("}");
                std::fflush(stdout);
                wb = {};
                ws = {};
                wc = {};
            }
        }
        std::printf("],");
        print_acc("begin", begin);
        std::printf(",");
        print_acc("set", set);
        std::printf(",");
        print_acc("commit", commit);
        std::printf(",");
        print_acc("total", total);
        std::printf(",\"check\":%s",
                    h.try_get(ids[0], "p0", core::Key::none()) ? "true" : "false");
        const std::uint64_t reads = argc > 6 ? std::strtoull(argv[6], nullptr, 10) : 0;
        if (reads) {
            hh.reset();
            made.reset();
            Acc open_acc, first_acc, reads_acc, commit_acc;
            auto q0 = qai::c;
            double t0 = now_ms();
            made.emplace(gyldan::shared::open(place));
            hh.emplace(made->storage->get_handle("main"));
            open_acc.wall = now_ms() - t0;
            open_acc.n = 1;
            add(open_acc.sum, q0, qai::c);
            std::mt19937_64 rr(99);
            for (std::uint64_t r = 0; r < reads; ++r) {
                const auto &iid = ids[rr() % ids.size()];
                q0 = qai::c;
                t0 = now_ms();
                auto value = h.try_get(iid, "p0", core::Key::none());
                const double dt = now_ms() - t0;
                if (!value) std::fprintf(stderr, "missing value\n");
                auto &acc = r == 0 ? first_acc : reads_acc;
                acc.wall += dt;
                ++acc.n;
                add(acc.sum, q0, qai::c);
            }
            for (int k = 0; k < 3; ++k) {
                q0 = qai::c;
                t0 = now_ms();
                h.start_transaction();
                h.set(ids[rr() % ids.size()], "p0", core::Key::none(), integer(7 + k));
                h.commit();
                commit_acc.wall += now_ms() - t0;
                ++commit_acc.n;
                add(commit_acc.sum, q0, qai::c);
            }
            std::printf(",");
            print_acc("reopen_open", open_acc);
            std::printf(",");
            print_acc("reopen_first_read", first_acc);
            std::printf(",");
            print_acc("reopen_reads", reads_acc);
            std::printf(",");
            print_acc("reopen_commit", commit_acc);
        }
    } else {
        Acc create, commit;
        const auto a = qai::c;
        const double t0 = now_ms();
        h.start_transaction();
        std::vector<core::Uuid> ids;
        for (std::uint64_t i = 0; i < n; ++i) {
            ids.push_back(h.create_instance(concept_id, "", {{"p0", core::Key::none(), integer(i)}}));
        }
        const double t1 = now_ms();
        const auto b = qai::c;
        h.commit();
        const double t2 = now_ms();
        add(create.sum, a, b);
        create.wall = t1 - t0;
        create.n = n;
        add(commit.sum, b, qai::c);
        commit.wall = t2 - t1;
        commit.n = n;
        print_acc("create_per_instance", create);
        std::printf(",");
        print_acc("commit_per_instance", commit);
        std::printf(",\"check\":%s",
                    h.try_get(ids[n - 1], "p0", core::Key::none()) ? "true" : "false");
    }
    std::uint64_t seg_files = 0, seg_bytes = 0;
    for (const auto &entry : std::filesystem::recursive_directory_iterator(place)) {
        if (entry.is_regular_file()) {
            ++seg_files;
            seg_bytes += entry.file_size();
        }
    }
    std::printf(",\"files\":%llu,\"bytes\":%llu}\n", (unsigned long long)seg_files,
                (unsigned long long)seg_bytes);
    if (trace_file) std::fclose(trace_file);
    return 0;
}

int main(int argc, char **argv) {
    std::set_terminate([] {
        std::fflush(stdout);
        try {
            if (auto e = std::current_exception()) std::rethrow_exception(e);
            std::fprintf(stderr, "terminate without exception\n");
        } catch (const std::exception &error) {
            std::fprintf(stderr, "terminate: %s (%s)\n", error.what(), typeid(error).name());
        } catch (...) {
            std::fprintf(stderr, "terminate: unknown\n");
        }
        std::fflush(stderr);
        std::_Exit(5);
    });
    try {
        return run(argc, argv);
    } catch (const std::exception &error) {
        std::fflush(stdout);
        std::fprintf(stderr, "exception: %s (%s)\n", error.what(), typeid(error).name());
        return 3;
    } catch (...) {
        std::fflush(stdout);
        std::fprintf(stderr, "unknown exception\n");
        return 4;
    }
}
