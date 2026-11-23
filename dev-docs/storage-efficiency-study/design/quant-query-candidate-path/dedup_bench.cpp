// Stand-alone micro-benchmark (not part of the repo) of the candidate-deduplication step.
// Mirrors gyldan::base::Uuid (16-byte std::array, defaulted ==/<=>, FNV-1a std::hash) and
// ModelView::exact_instances (std::ranges::find over the growing result vector), against
// vector + unordered_set membership and the std::set used by make_query_cursor.
#include <algorithm>
#include <array>
#include <chrono>
#include <compare>
#include <cstdint>
#include <cstdio>
#include <random>
#include <set>
#include <unordered_set>
#include <vector>

struct Uuid {
    std::array<std::uint8_t, 16> bytes_{};
    friend constexpr bool operator==(const Uuid &, const Uuid &) noexcept = default;
    friend constexpr std::strong_ordering operator<=>(const Uuid &, const Uuid &) noexcept = default;
};
struct UuidHash {
    std::size_t operator()(const Uuid &u) const noexcept {
        std::uint64_t s = 0xcbf29ce484222325ull;
        for (auto b : u.bytes_) s = (s ^ b) * 0x100000001b3ull;
        return static_cast<std::size_t>(s);
    }
};

static std::vector<Uuid> make(std::size_t n) {
    std::mt19937_64 rng(42);
    std::vector<Uuid> v(n);
    for (auto &u : v) {
        std::uint64_t a = rng(), b = rng();
        for (int i = 0; i < 8; ++i) { u.bytes_[i] = std::uint8_t(a >> (8 * i)); u.bytes_[8 + i] = std::uint8_t(b >> (8 * i)); }
        u.bytes_[6] = (u.bytes_[6] & 0x0f) | 0x40; // v4-like
    }
    return v;
}

template <class F> static double ms(F &&f, int reps) {
    double best = 1e300;
    for (int r = 0; r < reps; ++r) {
        auto t = std::chrono::steady_clock::now();
        f();
        double el = std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - t).count();
        best = std::min(best, el);
    }
    return best;
}

int main() {
    volatile std::size_t sink = 0;
    for (std::size_t n : {100u, 1000u, 10000u, 30000u, 100000u}) {
        const auto in = make(n);
        int reps = n <= 10000 ? 5 : 1;
        double linear = ms([&] {
            std::vector<Uuid> result;
            for (const auto &u : in)
                if (std::ranges::find(result, u) == result.end()) result.push_back(u);
            sink = sink + result.size();
        }, reps);
        double hashed = ms([&] {
            std::vector<Uuid> result;
            std::unordered_set<Uuid, UuidHash> seen;
            seen.reserve(n);
            for (const auto &u : in)
                if (seen.insert(u).second) result.push_back(u);
            sink = sink + result.size();
        }, reps);
        double treeset = ms([&] {
            std::set<Uuid> seen;
            std::vector<Uuid> result;
            for (const auto &u : in)
                if (seen.insert(u).second) result.push_back(u);
            sink = sink + result.size();
        }, reps);
        std::printf("{\"n\": %zu, \"linear_find_ms\": %.4f, \"unordered_set_ms\": %.4f, \"std_set_ms\": %.4f, "
                    "\"linear_ns_per_compare\": %.4f}\n",
                    n, linear, hashed, treeset, linear * 1e6 / (double(n) * double(n - 1) / 2.0));
    }
    return int(sink & 1u) * 0;
}
