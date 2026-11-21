// Micro-benchmark of NativeUnitStorage::Writer::execute's operations-log growth
// (gyldan-shared/include/gyldan/shared/native_store.h:370-387): reserve(size()+1)
// before every push_back, versus geometric growth. Operation mirrors :186-192.
#include <chrono>
#include <cstddef>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <optional>
#include <vector>

enum class OperationKind { intern, put, erase, record };
struct InternId { std::uint64_t v; };
struct RecordNumber { std::uint64_t v; };
struct Operation {
    OperationKind kind;
    std::vector<std::byte> key;
    std::vector<std::byte> value;
    std::optional<InternId> intern;
    std::optional<RecordNumber> record;
};

static Operation make(std::size_t i) {
    // 14 ops per 1-property instance: 8 interns (key ~18 B, no value), 6 puts (key ~24 B, value ~16 B)
    const bool is_intern = (i % 14) < 8;
    Operation op{is_intern ? OperationKind::intern : OperationKind::put,
                 std::vector<std::byte>(is_intern ? 18 : 24, std::byte{1}),
                 is_intern ? std::vector<std::byte>{} : std::vector<std::byte>(16, std::byte{2}),
                 {}, {}};
    return op;
}

volatile std::uint64_t sink = 0;

template <bool Exact> double run(std::size_t m) {
    std::vector<Operation> ops;
    const auto t0 = std::chrono::steady_clock::now();
    for (std::size_t i = 0; i < m; ++i) {
        Operation op = make(i);
        if constexpr (Exact) {
            ops.reserve(ops.size() + 1);
        } else {
            if (ops.size() == ops.capacity()) {
                ops.reserve(std::max<std::size_t>(16, 2 * ops.capacity()));
            }
        }
        op.intern = InternId{i};
        ops.push_back(std::move(op));
    }
    const auto t1 = std::chrono::steady_clock::now();
    sink += ops.size();
    return std::chrono::duration<double>(t1 - t0).count();
}

int main(int argc, char **argv) {
    std::printf("sizeof(Operation)=%zu\n", sizeof(Operation));
    const std::size_t ms[] = {3500, 14000, 28008, 56000, 140000};
    const int reps = argc > 1 ? std::atoi(argv[1]) : 3;
    for (auto m : ms) {
        double best_exact = 1e9, best_geo = 1e9;
        for (int r = 0; r < reps; ++r) {
            const double e = run<true>(m);
            const double g = run<false>(m);
            best_exact = e < best_exact ? e : best_exact;
            best_geo = g < best_geo ? g : best_geo;
        }
        const double moves = double(m) * double(m - 1) / 2.0;
        std::printf("m=%7zu exact=%9.4f s  geometric=%8.5f s  moves=%.3e  ns/move=%.3f  bytes_moved=%.2f GB\n",
                    m, best_exact, best_geo, moves, (best_exact - best_geo) / moves * 1e9,
                    moves * sizeof(Operation) / 1e9);
        std::fflush(stdout);
    }
}
