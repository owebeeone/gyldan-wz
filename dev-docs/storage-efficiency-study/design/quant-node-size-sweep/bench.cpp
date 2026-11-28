// Node-size sweep: one run of one (bplus_node_size, radix_node_size) layout.
//
// Production assembly (gyldan::shared): mapped segment files, journal, engine
// model. The layout and segment size are runtime options, so one executable
// covers every configuration; the driver (run_sweep.py) starts one process per
// run.
//
// Workload: preload PRELOAD records, then repeat transactions that each modify
// 10 existing records and add 10 new ones, for SECONDS of wall clock (or for
// exactly FIXED_TXNS transactions when that argument is non-zero, which makes
// the byte counts comparable between layouts).
//
// Prints one JSON object on stdout.
#include <algorithm>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <exception>
#include <filesystem>
#include <fstream>
#include <random>
#include <string>
#include <system_error>
#include <typeinfo>
#include <vector>

#include <gyldan/shared/shared.h>

namespace {

namespace fs = std::filesystem;
namespace core = gyldan::core;
namespace s = gyldan::shared;

constexpr std::uint64_t modified_per_txn = 10;
constexpr std::uint64_t added_per_txn = 10;
constexpr std::uint64_t preload_batch = 250;

using Clock = std::chrono::steady_clock;

double seconds_since(Clock::time_point from) {
    return std::chrono::duration<double>(Clock::now() - from).count();
}

core::Value integer(std::int64_t value) {
    return core::Value::integer(core::NumericCodec::integer(value));
}

struct Footprint {
    std::uint64_t segment_files = 0;
    std::uint64_t segment_bytes = 0;
    std::uint64_t root_bytes = 0;
    std::uint64_t journal_bytes = 0;
    std::uint64_t other_bytes = 0;
};

// Classifies by the catalog's file names: <stem>...s<16 hex>.gyldan is a
// segment, ...root.gyldan the unit root, *.jrnl a journal.
Footprint measure(const fs::path &place) {
    Footprint result;
    for (const auto &entry : fs::recursive_directory_iterator(place)) {
        if (!entry.is_regular_file()) {
            continue;
        }
        const auto name = entry.path().filename().string();
        const auto size = static_cast<std::uint64_t>(entry.file_size());
        if (name.ends_with(".root.gyldan")) {
            result.root_bytes += size;
        } else if (name.ends_with(".gyldan")) {
            ++result.segment_files;
            result.segment_bytes += size;
        } else if (name.ends_with(".jrnl")) {
            result.journal_bytes += size;
        } else {
            result.other_bytes += size;
        }
    }
    return result;
}

std::uint64_t big_endian(const std::vector<char> &bytes, std::size_t at) {
    std::uint64_t value = 0;
    for (std::size_t i = 0; i < 8; ++i) {
        value = (value << 8) | static_cast<unsigned char>(bytes[at + i]);
    }
    return value;
}

std::vector<char> read_at(const fs::path &file, std::uint64_t offset, std::size_t count) {
    std::vector<char> bytes(count);
    std::ifstream stream(file, std::ios::binary);
    stream.seekg(static_cast<std::streamoff>(offset));
    stream.read(bytes.data(), static_cast<std::streamsize>(count));
    if (!stream) {
        bytes.clear();
    }
    return bytes;
}

// The allocation mark of the latest generation, as linear bytes of address
// space: (segment - 1) * capacity + next_free. It counts segment headers and
// skipped tails, like the files do, but is not rounded up to a whole segment.
// Decoded from the files: the root's two head slots (512 and 4096) name the
// newest generation descriptor, which records the mark. Returns 0 when the
// files cannot be decoded.
std::uint64_t used_bytes(const fs::path &place, std::uint64_t capacity) {
    constexpr std::uint64_t head_magic = 0x67796c6865616432ULL;
    constexpr std::uint64_t generation_kind = 0x67796c6767656e31ULL;
    fs::path root;
    std::vector<fs::path> files;
    for (const auto &entry : fs::recursive_directory_iterator(place)) {
        const auto name = entry.path().filename().string();
        if (name.ends_with(".root.gyldan")) {
            root = entry.path();
        } else if (name.ends_with(".gyldan")) {
            files.push_back(entry.path());
        }
    }
    const auto heads = read_at(root, 0, 8192);
    if (heads.empty()) {
        return 0;
    }
    std::uint64_t sequence = 0;
    std::uint64_t address = 0;
    for (const std::size_t at : {std::size_t{512}, std::size_t{4096}}) {
        if (big_endian(heads, at + 8) == head_magic && big_endian(heads, at) > sequence) {
            sequence = big_endian(heads, at);
            address = big_endian(heads, at + 24);
        }
    }
    if (sequence == 0) {
        return 0;
    }
    char suffix[40];
    std::snprintf(suffix, sizeof suffix, ".s%016llx.gyldan",
                  static_cast<unsigned long long>(address >> 48));
    for (const auto &file : files) {
        if (!file.filename().string().ends_with(suffix)) {
            continue;
        }
        const auto descriptor = read_at(file, address & ((std::uint64_t{1} << 48) - 1), 40);
        if (descriptor.empty() || big_endian(descriptor, 0) != generation_kind) {
            return 0;
        }
        return (big_endian(descriptor, 24) - 1) * capacity + big_endian(descriptor, 32);
    }
    return 0;
}

// Database files may be read-only, which stops remove_all on Windows.
void remove_tree(const fs::path &place) {
    std::error_code ignored;
    if (!fs::exists(place, ignored)) {
        return;
    }
    for (const auto &entry : fs::recursive_directory_iterator(place, ignored)) {
        fs::permissions(entry.path(), fs::perms::all, fs::perm_options::add, ignored);
    }
    fs::remove_all(place);
}

struct Stat {
    std::vector<double> values;
    double total = 0;

    void add(double value) {
        values.push_back(value);
        total += value;
    }
    double mean() const {
        return values.empty() ? 0 : total / static_cast<double>(values.size());
    }
    double quantile(double q) {
        if (values.empty()) {
            return 0;
        }
        std::sort(values.begin(), values.end());
        const auto index = static_cast<std::size_t>(q * static_cast<double>(values.size() - 1));
        return values[index];
    }
};

int run(int argc, char **argv) {
    if (argc < 7) {
        std::fprintf(stderr, "usage: bench DBDIR BPLUS RADIX SEGMENT_KIB SECONDS PRELOAD [SEED] "
                             "[FIXED_TXNS]\n");
        return 2;
    }
    const fs::path place = argv[1];
    const std::uint64_t bplus = std::strtoull(argv[2], nullptr, 10);
    const std::uint64_t radix = std::strtoull(argv[3], nullptr, 10);
    const std::uint64_t segment_kib = std::strtoull(argv[4], nullptr, 10);
    const double seconds = std::strtod(argv[5], nullptr);
    const std::uint64_t preload = std::strtoull(argv[6], nullptr, 10);
    const std::uint64_t seed = argc > 7 ? std::strtoull(argv[7], nullptr, 10) : 1234;
    const std::uint64_t fixed_txns = argc > 8 ? std::strtoull(argv[8], nullptr, 10) : 0;
    if (preload < modified_per_txn) {
        std::fprintf(stderr, "PRELOAD must be at least %llu\n",
                     static_cast<unsigned long long>(modified_per_txn));
        return 2;
    }

    remove_tree(place);
    fs::create_directories(place);

    s::Options options;
    options.segment_size = s::ByteCount::kibibytes(segment_kib);
    options.tree_layout = {.bplus_node_size = bplus, .radix_node_size = radix};
    // The run measures throughput and bytes, not directory-creation
    // durability; this lets the database sit on ReFS as well as NTFS.
    options.directory_durability = s::DirectoryCreationPolicy::allow_best_effort;

    std::uint64_t transactions = 0;
    std::uint64_t modified = 0;
    std::uint64_t added = 0;
    double preload_s = 0;
    double elapsed_s = 0;
    Stat begin_ms;
    Stat ops_ms;
    Stat commit_ms;
    Footprint before;
    std::uint64_t used_before = 0;
    const std::uint64_t capacity = segment_kib * 1024;
    bool check = true;
    std::uint64_t records = 0;
    {
        auto database = s::create(place, s::DatabaseStem::from_text("db"), options);
        {
            auto root = database.storage->get_handle("main");

            root.start_transaction();
            const auto kind = root.create_instance(core::builtins::concept_id, "Item", {});
            const auto definition = root.create_instance(
                core::builtins::property_id, "p0",
                {{"property_type", core::Key::none(), core::Value::string("number")},
                 {"required", core::Key::none(), core::Value::boolean(false)}});
            root.set(kind, "properties", core::Key::text("p0"), core::Value::reference(definition));
            root.commit();

            std::vector<core::Uuid> ids;
            std::vector<std::int64_t> expected;
            const auto preload_start = Clock::now();
            for (std::uint64_t start = 0; start < preload; start += preload_batch) {
                root.start_transaction();
                for (std::uint64_t i = start; i < std::min(preload, start + preload_batch); ++i) {
                    const auto value = static_cast<std::int64_t>(i);
                    ids.push_back(
                        root.create_instance(kind, "", {{"p0", core::Key::none(), integer(value)}}));
                    expected.push_back(value);
                }
                root.commit();
            }
            preload_s = seconds_since(preload_start);
            before = measure(place);
            used_before = used_bytes(place, capacity);

            std::mt19937_64 rng(seed);
            std::vector<std::size_t> chosen;
            std::int64_t next_value = 1'000'000;
            const auto start = Clock::now();
            while (fixed_txns != 0 ? transactions < fixed_txns : seconds_since(start) < seconds) {
                // Ten distinct existing records, uniform over everything stored so far.
                chosen.clear();
                while (chosen.size() < modified_per_txn) {
                    const auto pick = static_cast<std::size_t>(rng() % ids.size());
                    if (std::find(chosen.begin(), chosen.end(), pick) == chosen.end()) {
                        chosen.push_back(pick);
                    }
                }
                const auto a = Clock::now();
                root.start_transaction();
                const auto a2 = Clock::now();
                for (const auto pick : chosen) {
                    root.set(ids[pick], "p0", core::Key::none(), integer(next_value));
                    expected[pick] = next_value++;
                }
                for (std::uint64_t i = 0; i < added_per_txn; ++i) {
                    ids.push_back(root.create_instance(
                        kind, "", {{"p0", core::Key::none(), integer(next_value)}}));
                    expected.push_back(next_value++);
                }
                const auto b = Clock::now();
                root.commit();
                const auto c = Clock::now();
                begin_ms.add(std::chrono::duration<double, std::milli>(a2 - a).count());
                ops_ms.add(std::chrono::duration<double, std::milli>(b - a2).count());
                commit_ms.add(std::chrono::duration<double, std::milli>(c - b).count());
                ++transactions;
                modified += modified_per_txn;
                added += added_per_txn;
            }
            elapsed_s = seconds_since(start);

            // Read-back: sample across the whole id range, plus the last record.
            records = ids.size();
            const std::size_t step = std::max<std::size_t>(1, ids.size() / 997);
            for (std::size_t i = 0; i < ids.size(); i += step) {
                const auto got = root.try_get(ids[i], "p0", core::Key::none());
                check = check && got && *got == integer(expected[i]);
            }
            const auto last = root.try_get(ids.back(), "p0", core::Key::none());
            check = check && last && *last == integer(expected.back());
        }
        const auto failures = database.storage->sealing_failures();
        check = check && failures.empty();
        database.storage.reset();
    }
    const auto after = measure(place);
    const auto used_after = used_bytes(place, capacity);

    const auto txns = static_cast<double>(std::max<std::uint64_t>(transactions, 1));
    const auto grown = static_cast<double>(after.segment_bytes - before.segment_bytes);
    std::printf(
        "{\"bplus\":%llu,\"radix\":%llu,\"segment_kib\":%llu,\"seconds\":%.1f,\"preload\":%llu,"
        "\"seed\":%llu,\"fixed_txns\":%llu,\"preload_s\":%.3f,\"elapsed_s\":%.3f,"
        "\"transactions\":%llu,\"modified\":%llu,\"added\":%llu,\"records\":%llu,"
        "\"txn_per_s\":%.2f,\"record_ops_per_s\":%.1f,"
        "\"begin_ms_mean\":%.4f,\"begin_ms_median\":%.4f,"
        "\"ops_ms_mean\":%.4f,\"ops_ms_median\":%.4f,\"commit_ms_mean\":%.4f,"
        "\"commit_ms_median\":%.4f,\"commit_ms_p90\":%.4f,"
        "\"segment_files_before\":%llu,\"segment_bytes_before\":%llu,"
        "\"segment_files\":%llu,\"segment_bytes\":%llu,\"root_bytes\":%llu,\"journal_bytes\":%llu,"
        "\"other_bytes\":%llu,\"segment_bytes_per_txn\":%.1f,\"segment_bytes_per_record_op\":%.1f,"
        "\"journal_bytes_before\":%llu,\"journal_bytes_per_txn\":%.1f,"
        "\"used_bytes_before\":%llu,\"used_bytes\":%llu,\"used_bytes_per_txn\":%.1f,"
        "\"check\":%s}\n",
        static_cast<unsigned long long>(bplus), static_cast<unsigned long long>(radix),
        static_cast<unsigned long long>(segment_kib), seconds,
        static_cast<unsigned long long>(preload), static_cast<unsigned long long>(seed),
        static_cast<unsigned long long>(fixed_txns), preload_s, elapsed_s,
        static_cast<unsigned long long>(transactions), static_cast<unsigned long long>(modified),
        static_cast<unsigned long long>(added), static_cast<unsigned long long>(records),
        static_cast<double>(transactions) / elapsed_s,
        static_cast<double>(modified + added) / elapsed_s, begin_ms.mean(),
        begin_ms.quantile(0.5), ops_ms.mean(), ops_ms.quantile(0.5),
        commit_ms.mean(), commit_ms.quantile(0.5), commit_ms.quantile(0.9),
        static_cast<unsigned long long>(before.segment_files),
        static_cast<unsigned long long>(before.segment_bytes),
        static_cast<unsigned long long>(after.segment_files),
        static_cast<unsigned long long>(after.segment_bytes),
        static_cast<unsigned long long>(after.root_bytes),
        static_cast<unsigned long long>(after.journal_bytes),
        static_cast<unsigned long long>(after.other_bytes), grown / txns,
        grown / (txns * static_cast<double>(modified_per_txn + added_per_txn)),
        static_cast<unsigned long long>(before.journal_bytes),
        static_cast<double>(after.journal_bytes - before.journal_bytes) / txns,
        static_cast<unsigned long long>(used_before), static_cast<unsigned long long>(used_after),
        used_before != 0 && used_after >= used_before
            ? static_cast<double>(used_after - used_before) / txns
            : 0.0,
        check ? "true" : "false");
    return check ? 0 : 6;
}

} // namespace

int main(int argc, char **argv) {
    std::set_terminate([] {
        std::fprintf(stderr, "terminate called\n");
        std::_Exit(3);
    });
    try {
        return run(argc, argv);
    } catch (const std::exception &error) {
        std::fprintf(stderr, "error: %s (%s)\n", error.what(), typeid(error).name());
        return 4;
    } catch (...) {
        std::fprintf(stderr, "error: unknown exception\n");
        return 5;
    }
}
