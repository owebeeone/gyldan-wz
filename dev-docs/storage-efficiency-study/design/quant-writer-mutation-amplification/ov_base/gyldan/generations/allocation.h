#pragma once
#include <algorithm>
#include <cstring>
#include <map>
#include <new>
#include <span>
#include <utility>
#include <gyldan/generations/segment_pointer.h>
#include <gyldan/store/layout.h>
#include <qwm_count.h>

namespace gyldan::generations {
struct UsedExtent {
    SegmentNumber segment;
    base::ByteOffset end;
    friend bool operator==(const UsedExtent &, const UsedExtent &) = default;
};
class Checkpoint;
template <class Space>
concept CheckpointProvider =
    DatabaseSpace<Space> && requires(typename Space::context *context, const Checkpoint &before,
                                     const Checkpoint &after, std::span<const UsedExtent> used) {
        { Space::begin_generation(context, before) } -> std::same_as<void>;
        { Space::prepare_checkpoint(context, before, after, used) } -> std::same_as<void>;
        { Space::publication_succeeded(context) } noexcept -> std::same_as<void>;
        { Space::abandon_publication(context) } noexcept -> std::same_as<void>;
    };

template <class T, class Space, Checking Check = default_check> struct Allocation {
    SegmentPtr<T, Space, Check> pointer;
    T *address;
};

template <WritableSpace Space, Checking Check = default_check> class BumpAllocator {
    typename Space::context *space_;
    AllocationMark floor_;
    AllocationMark mark_;
    SegmentSize capacity_;
    std::map<SegmentNumber, base::ByteOffset> used_;

  public:
    BumpAllocator(Space &space, AllocationMark from, SegmentSize configured)
        : space_(space.context_handle()), floor_(from), mark_(from), capacity_(configured) {
        if (Space::capacity(space_) != configured ||
            detail::raw(from.next_free()) > detail::raw(configured)) {
            throw InvalidUse(UsageFault::invalid_segment_size);
        }
        used_.emplace(from.segment(), from.next_free());
    }

    AllocationMark floor() const noexcept {
        return floor_;
    }

    AllocationMark mark() const noexcept {
        return mark_;
    }

    const auto &used_ends() const noexcept {
        return used_;
    }

    base::ByteCount largest_allocation() const noexcept {
        constexpr auto metadata_end = detail::first_object + sizeof(detail::AllocationHeader);
        constexpr auto first_at_strict_alignment = (metadata_end + 4095) & ~std::uint64_t{4095};
        return base::ByteCount::bytes(detail::raw(capacity_) - first_at_strict_alignment);
    }

    Allocation<std::byte, Space, Check>
    allocate(base::ByteCount bytes, base::Alignment alignment,
             GenerationNumber generation = GenerationNumber::first(),
             store::ObjectType type = store::ObjectType::none()) {
        qwm::Timer qwm_timer(qwm::c.alloc_ns);
        if (bytes.is_zero()) {
            throw store::AllocationRefused(store::AllocationFault::zero_size);
        }
        if (bytes > largest_allocation()) {
            throw store::AllocationRefused(store::AllocationFault::too_large);
        }
        if (detail::raw(alignment) > 4096) {
            throw store::AllocationRefused(store::AllocationFault::alignment_too_large);
        }
        const auto aligned = std::max(std::uint64_t{8}, detail::raw(alignment));
        auto candidate = mark_;
        for (;;) {
            const auto offset = detail::raw(candidate.next_free());
            const auto payload =
                (offset + sizeof(detail::AllocationHeader) + aligned - 1) & ~(aligned - 1);
            const auto capacity = detail::raw(capacity_);
            if (payload <= capacity && detail::raw(bytes) <= capacity - payload) {
                try {
                    auto view = [&] {
                        if constexpr (requires {
                                          Space::allocation_view(space_, candidate.segment());
                                      }) {
                            return Space::allocation_view(space_, candidate.segment());
                        } else {
                            return Space::view(space_, candidate.segment());
                        }
                    }();
                    if (!view.is_known()) {
                        if (detail::raw(candidate.next_free()) != detail::first_object) {
                            throw InvalidUse(UsageFault::mark_outside_objects);
                        }
                        view = Space::create(space_, candidate.segment(), capacity_);
                    }
                    if (detail::raw(view.end()) != capacity) {
                        throw InvalidUse(UsageFault::invalid_segment_size);
                    }
                    auto [entry, inserted] = used_.try_emplace(
                        candidate.segment(), base::ByteOffset::at(detail::first_object));
                    static_cast<void>(inserted);
                    const auto end = payload + detail::raw(bytes);
                    std::memset(view.base() + offset, 0, static_cast<std::size_t>(end - offset));
                    auto *header = std::construct_at(reinterpret_cast<detail::AllocationHeader *>(
                        view.base() + payload - sizeof(detail::AllocationHeader)));
                    header->kind = detail::allocation_kind;
                    header->size = detail::raw(bytes);
                    header->alignment = aligned;
                    header->type = detail::raw(type);
                    header->generation = detail::raw(generation);
                    header->valid = std::uint64_t{1};
                    ++qwm::c.allocs;
                    qwm::c.alloc_bytes += detail::raw(bytes);
                    qwm::mix(detail::raw(candidate.segment()));
                    qwm::mix(payload);
                    qwm::mix(detail::raw(bytes));
                    qwm::mix(aligned);
                    qwm::mix(detail::raw(type));
                    qwm::mix(detail::raw(generation));
                    if (qwm::record_extents) {
                        qwm::extents.push_back(
                            {view.base() + payload - sizeof(detail::AllocationHeader),
                             static_cast<std::size_t>(detail::raw(bytes)) +
                                 sizeof(detail::AllocationHeader)});
                    }
                    Space::register_allocation(space_, candidate.segment(),
                                               base::ByteOffset::at(payload), bytes, header);
                    mark_ = AllocationMark::at(candidate.segment(), base::ByteOffset::at(end));
                    entry->second = mark_.next_free();
                    return {detail::PointerAccess::make<std::byte, Space, Check>(
                                space_,
                                (std::uint64_t{detail::raw(candidate.segment())} << 48) | payload),
                            view.base() + payload};
                } catch (const std::bad_alloc &) {
                    throw store::AllocationRefused(store::AllocationFault::no_room);
                }
            }
            candidate = AllocationMark::at(candidate.segment().next(),
                                           base::ByteOffset::at(detail::first_object));
        }
    }

    template <class T, class... Args> Allocation<T, Space, Check> create(Args &&...args) {
        static_assert(base::StoreObject<T>);
        auto result = allocate(base::ByteCount::of<T>(), base::Alignment::of<T>());
        T *object =
            std::construct_at(reinterpret_cast<T *>(result.address), std::forward<Args>(args)...);
        return {result.pointer.template as<T>(), object};
    }

    void rewind(AllocationMark to) {
        if (to < floor_ || to > mark_) {
            throw InvalidUse(UsageFault::rewind_outside_commit);
        }
        // Every segment at/below the current frontier is retained physically.
        auto entry = used_.find(to.segment());
        if (entry == used_.end()) {
            throw InvalidUse(UsageFault::rewind_outside_commit);
        }
        entry->second = to.next_free();
        used_.erase(std::next(entry), used_.end());
        mark_ = to;
    }
};
} // namespace gyldan::generations

namespace gyldan::base {
template <class T, class Space, generations::Checking Check>
struct holds_no_address<generations::Allocation<T, Space, Check>> : std::false_type {};
} // namespace gyldan::base
