// Times the root-head decode's checksum work: base::Crc32c over 248 bytes (root_codec.h:93-96),
// done twice per Publication::load (load_live_head, root_codec.h:257-272). Includes the workspace
// header read-only; builds only in this scratch directory.
#include <chrono>
#include <cstdio>
#include <vector>
#include "gyldan/base/crc32c.h"
int main() {
    std::vector<std::uint8_t> buf(256);
    for (std::size_t i = 0; i < buf.size(); ++i) buf[i] = static_cast<std::uint8_t>(i * 37 + 11);
    volatile std::uint32_t sink = 0;
    const int n = 2000000;
    double best = 1e9;
    for (int rep = 0; rep < 5; ++rep) {
        auto t0 = std::chrono::steady_clock::now();
        for (int i = 0; i < n; ++i) {
            buf[0] = static_cast<std::uint8_t>(i);
            auto c = gyldan::base::Crc32c::of(gyldan::base::ByteView(buf.data(), 248));
            sink = sink ^ gyldan::base::NumberAccess::raw(c);
        }
        auto t1 = std::chrono::steady_clock::now();
        double ns = std::chrono::duration<double, std::nano>(t1 - t0).count() / n;
        if (ns < best) best = ns;
    }
    std::printf("{\"crc32c_248B_ns\": %.1f, \"per_head_pair_ns\": %.1f}\n", best, 2 * best);
    return 0;
}
