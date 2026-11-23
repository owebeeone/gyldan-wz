#pragma once
// SCRATCH OVERLAY of gyldan-generations/include/gyldan/generations/allocation_index.h
// (allocation-index-resume-scan quantification). QAI_RESUME=0 keeps today's logic exactly
// (only counters added); QAI_RESUME=1 adds the per-index scanned_ high-water mark.
#include <cstring>
#include <gyldan/generations/segment_space.h>
#include <qai_count.h>

#ifndef QAI_RESUME
#define QAI_RESUME 0
#endif

namespace gyldan::generations {
using AllocationMetadata = detail::AllocationHeader;

// Process-private holder lookup. Prefix parsing belongs to generations, not
// to a file provider. No address is persisted in this index.
class AllocationIndex {
    std::unique_ptr<std::atomic<AllocationMetadata *>[]> entries_;
    base::ByteCount capacity_;
#if QAI_RESUME
    // End (8-aligned) of the contiguous prefix [first_object, scanned_) whose allocations
    // have all been inserted. 0 means nothing scanned yet.
    std::atomic<std::uint64_t> scanned_{0};

    void advance(std::uint64_t to) noexcept {
        auto seen = scanned_.load(std::memory_order_relaxed);
        while (seen < to &&
               !scanned_.compare_exchange_weak(seen, to, std::memory_order_release,
                                               std::memory_order_relaxed)) {
        }
    }
#endif

    void store_range(std::uint64_t first, std::uint64_t end, AllocationMetadata *header,
                     bool) noexcept {
        for (auto at = first; at < end; ++at) {
            entries_[at].store(header, std::memory_order_release);
        }
    }

  public:
    explicit AllocationIndex(base::ByteCount capacity)
        : entries_((qai::c.ctor_ns -= qai::now_ns(),
                    std::make_unique<std::atomic<AllocationMetadata *>[]>(
                        static_cast<std::size_t>(detail::raw(capacity) / 8)))),
          capacity_(capacity) {
        qai::c.ctor_ns += qai::now_ns();
        ++qai::c.ctor;
    }

    void clear() noexcept {
        ++qai::c.clear;
        for (std::uint64_t i = 0; i < detail::raw(capacity_) / 8; ++i) {
            entries_[i].store(nullptr, std::memory_order_relaxed);
        }
#if QAI_RESUME
        scanned_.store(0, std::memory_order_release);
#endif
    }

    void insert(base::ByteOffset offset, base::ByteCount size,
                AllocationMetadata *header) noexcept {
        const auto first = detail::raw(offset) / 8;
        const auto end = (detail::raw(offset) + detail::raw(size) + 7) / 8;
        ++qai::c.ext_insert;
        qai::c.ext_stores += end - first;
#if QAI_RESUME
        // Bytes below the high-water mark are being reused (only after an in-place
        // rewind): lower the mark to this header before publishing the new entries.
        const auto header_at = detail::raw(offset) - sizeof(AllocationMetadata);
        auto seen = scanned_.load(std::memory_order_acquire);
        while (seen > header_at &&
               !scanned_.compare_exchange_weak(seen, header_at, std::memory_order_acq_rel,
                                               std::memory_order_acquire)) {
        }
        if (seen > header_at) {
            ++qai::c.lowered;
        }
#endif
        store_range(first, end, header, false);
    }

    AllocationMetadata *find(SegmentView view, base::ByteOffset offset) {
        ++qai::c.find;
        const auto at = detail::raw(offset);
        if (at >= detail::raw(capacity_)) {
            ++qai::c.oob;
            return nullptr;
        }
        if (auto *cached = entries_[at / 8].load(std::memory_order_acquire)) {
            ++qai::c.hit;
            return cached;
        }
        ++qai::c.miss;
        if (view.sealing() == Sealing::sealed) {
            ++qai::c.miss_sealed;
        }
        const double t0 = qai::now_ns();
        std::uint64_t parsed = 0;
        auto cursor = detail::raw(view.first_object());
#if QAI_RESUME
        {
            const auto high = scanned_.load(std::memory_order_acquire);
            if (high > cursor) {
                if (at < high) {
                    // Every allocation below high is indexed; re-read the entry after the
                    // acquire of high (a concurrent scan may have just published it).
                    if (auto *late = entries_[at / 8].load(std::memory_order_acquire)) {
                        qai::c.miss_ns += qai::now_ns() - t0;
                        ++qai::c.miss_found;
                        return late;
                    }
                    ++qai::c.early_null;
                    qai::c.miss_ns += qai::now_ns() - t0;
                    return nullptr;
                }
                qai::c.skipped_bytes += high - cursor;
                cursor = high;
            }
        }
#endif
        const auto start = cursor;
        const auto end = detail::raw(view.end());
        AllocationMetadata *result = nullptr;
        while (cursor <= at && cursor + sizeof(AllocationMetadata) <= end) {
            AllocationMetadata header;
            std::memcpy(&header, view.base() + cursor, sizeof(header));
            if (header.kind.value() != detail::allocation_kind) {
                if (header.kind.value() != 0) {
                    throw base::Damaged(base::Damage::unknown_kind);
                }
                ++qai::c.zero_words;
                cursor += 8;
                continue;
            }
            const auto payload = cursor + sizeof(header);
            if (header.size.value() == 0 || header.size.value() > end - payload) {
                throw base::Damaged(base::Damage::invalid_value);
            }
            auto *found = reinterpret_cast<AllocationMetadata *>(view.base() + cursor);
            ++parsed;
            {
                const auto first = payload / 8;
                const auto last = (payload + header.size.value() + 7) / 8;
                if (entries_[first].load(std::memory_order_relaxed) == found) {
                    ++qai::c.reparsed;
                    qai::c.restores += last - first;
                }
                qai::c.scan_stores += last - first;
                store_range(first, last, found, true);
            }
            const auto next = (payload + header.size.value() + 7) & ~std::uint64_t{7};
#if QAI_RESUME
            advance(next);
#endif
            if (at >= payload && at - payload < header.size.value()) {
                result = found;
                cursor = next;
                break;
            }
            cursor = next;
        }
        const double t1 = qai::now_ns();
        qai::c.miss_ns += t1 - t0;
        qai::c.headers += parsed;
        qai::c.scan_bytes += cursor > start ? cursor - start : 0;
        if (result) {
            ++qai::c.miss_found;
        } else {
            ++qai::c.miss_null;
        }
        if (qai::trace) {
            qai::events.push_back({static_cast<std::uint32_t>(detail::raw(view.number())),
                                   view.sealing() == Sealing::sealed ? 1u : 0u, at, start, cursor,
                                   parsed, result ? 1u : 0u, t1 - t0, this});
        }
        return result;
    }
};
} // namespace gyldan::generations
