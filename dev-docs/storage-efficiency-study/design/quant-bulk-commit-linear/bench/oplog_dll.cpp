// Same pattern as oplog.cpp, exported for ctypes so it runs inside the venv
// python.exe process (same process heap / UCRT as the real _native .pyd).
#include <algorithm>
#include <chrono>
#include <cstddef>
#include <cstdint>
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
    const bool is_intern = (i % 14) < 8;
    return Operation{is_intern ? OperationKind::intern : OperationKind::put,
                     std::vector<std::byte>(is_intern ? 18 : 24, std::byte{1}),
                     is_intern ? std::vector<std::byte>{} : std::vector<std::byte>(16, std::byte{2}),
                     {}, {}};
}

static std::vector<Operation> *kept = nullptr;

// mode 0 = exact reserve(size()+1) (today), 1 = geometric, 2 = replay walk only
extern "C" __declspec(dllexport) double oplog_run(int mode, unsigned long long m) {
    std::vector<Operation> ops;
    const auto t0 = std::chrono::steady_clock::now();
    for (std::size_t i = 0; i < m; ++i) {
        Operation op = make(i);
        if (mode == 0) {
            ops.reserve(ops.size() + 1);
        } else if (ops.size() == ops.capacity()) {
            ops.reserve(std::max<std::size_t>(16, 2 * ops.capacity()));
        }
        op.intern = InternId{i};
        ops.push_back(std::move(op));
    }
    const auto t1 = std::chrono::steady_clock::now();
    volatile std::size_t s = ops.size();
    (void)s;
    return std::chrono::duration<double>(t1 - t0).count();
}

extern "C" __declspec(dllexport) unsigned long long oplog_sizeof() { return sizeof(Operation); }
