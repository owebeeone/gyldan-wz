#pragma once
#include <cstring>
#include <gyldan/generations/segment_space.h>

namespace gyldan::generations {
using AllocationMetadata = detail::AllocationHeader;

// Process-private holder lookup. Prefix parsing belongs to generations, not
// to a file provider. No address is persisted in this index.
class AllocationIndex {
    std::unique_ptr<std::atomic<AllocationMetadata *>[]> entries_;
    base::ByteCount capacity_;

  public:
    explicit AllocationIndex(base::ByteCount capacity)
        : entries_(std::make_unique<std::atomic<AllocationMetadata *>[]>(
              static_cast<std::size_t>(detail::raw(capacity) / 8))),
          capacity_(capacity) {}

    void clear() noexcept {
        for (std::uint64_t i = 0; i < detail::raw(capacity_) / 8; ++i) {
            entries_[i].store(nullptr, std::memory_order_relaxed);
        }
    }

    void insert(base::ByteOffset offset, base::ByteCount size,
                AllocationMetadata *header) noexcept {
        const auto first = detail::raw(offset) / 8;
        const auto end = (detail::raw(offset) + detail::raw(size) + 7) / 8;
        for (auto at = first; at < end; ++at) {
            entries_[at].store(header, std::memory_order_release);
        }
    }

    AllocationMetadata *find(SegmentView view, base::ByteOffset offset) {
        const auto at = detail::raw(offset);
        if (at >= detail::raw(capacity_)) {
            return nullptr;
        }
        if (auto *cached = entries_[at / 8].load(std::memory_order_acquire)) {
            return cached;
        }
        auto cursor = detail::raw(view.first_object());
        const auto end = detail::raw(view.end());
        while (cursor <= at && cursor + sizeof(AllocationMetadata) <= end) {
            AllocationMetadata header;
            std::memcpy(&header, view.base() + cursor, sizeof(header));
            if (header.kind.value() != detail::allocation_kind) {
                if (header.kind.value() != 0) {
                    throw base::Damaged(base::Damage::unknown_kind);
                }
                cursor += 8;
                continue;
            }
            const auto payload = cursor + sizeof(header);
            if (header.size.value() == 0 || header.size.value() > end - payload) {
                throw base::Damaged(base::Damage::invalid_value);
            }
            auto *found = reinterpret_cast<AllocationMetadata *>(view.base() + cursor);
            insert(base::ByteOffset::at(payload), base::ByteCount::bytes(header.size.value()),
                   found);
            if (at >= payload && at - payload < header.size.value()) {
                return found;
            }
            cursor = (payload + header.size.value() + 7) & ~std::uint64_t{7};
        }
        return nullptr;
    }
};
} // namespace gyldan::generations
