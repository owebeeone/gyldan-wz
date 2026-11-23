#pragma once
#include <atomic>
#include <bit>
#include <compare>
#include <functional>
#include <optional>
#include <type_traits>
#include <gyldan/generations/segment_space.h>

namespace gyldan::store {
struct LayoutAccess;
}

namespace gyldan::generations {
namespace detail {
constexpr std::uint64_t wire(std::uint64_t word) noexcept {
    if constexpr (std::endian::native == std::endian::little) {
        return std::byteswap(word);
    } else {
        return word;
    }
}
struct PointerAccess;
} // namespace detail

struct AnyTarget {
    template <class T> static constexpr void require_type() noexcept {}

    template <class Space>
    static void check(typename Space::context *, SegmentNumber, SegmentNumber, base::ByteOffset,
                      base::ByteCount) noexcept {}
};

template <class T, SegmentSpace Space, Checking Check = default_check> class SegmentPtr {
    template <class, SegmentSpace, Checking> friend class SegmentPtr;
    friend struct detail::PointerAccess;
    template <class> friend struct std::hash;
    typename Space::context *space_ = nullptr;
    std::uint64_t word_ = 0;

    constexpr SegmentPtr(typename Space::context *space, std::uint64_t word) noexcept
        : space_(word == 0 ? nullptr : space), word_(word) {}

  public:
    using element_type = T;
    using space_type = Space;
    SegmentPtr() noexcept = default;

    static constexpr SegmentPtr null() noexcept {
        return {};
    }

    static SegmentPtr at(Space &space, SegmentNumber segment, base::ByteOffset offset) {
        if (detail::raw(offset) == 0) {
            throw InvalidPointer(PointerFault::offset_zero);
        }
        if (detail::raw(offset) >= detail::offset_limit) {
            throw InvalidPointer(PointerFault::offset_too_large);
        }
        return {space.context_handle(),
                (std::uint64_t{detail::raw(segment)} << 48) | detail::raw(offset)};
    }

    static SegmentPtr from_address(T *target) {
        if (target == nullptr) {
            return {};
        }
        auto found = Space::locate(target);
        if (!found) {
            throw InvalidPointer(PointerFault::address_in_no_segment);
        }
        return {found->space,
                (std::uint64_t{detail::raw(found->segment)} << 48) | detail::raw(found->offset)};
    }

    template <class U, Checking Other>
        requires std::is_convertible_v<U *, T *>
    constexpr SegmentPtr(const SegmentPtr<U, Space, Other> &other) noexcept
        : space_(other.space_), word_(other.word_) {}

    constexpr bool is_null() const noexcept {
        return word_ == 0;
    }

    constexpr explicit operator bool() const noexcept {
        return !is_null();
    }

    constexpr SegmentNumber segment() const noexcept {
        return SegmentNumber::at(static_cast<std::uint16_t>(word_ >> 48));
    }

    constexpr base::ByteOffset offset() const noexcept {
        return base::ByteOffset::at(word_ & (detail::offset_limit - 1));
    }

    template <class U> constexpr SegmentPtr<U, Space, Check> as() const noexcept {
        return {space_, word_};
    }

    T *get() const {
        if (is_null()) {
            return nullptr;
        }
        if constexpr (Check == Checking::unchecked &&
                      requires { Space::address(space_, segment(), offset()); }) {
            return reinterpret_cast<T *>(Space::address(space_, segment(), offset()));
        } else {
            auto view = Space::view(space_, segment());
            if constexpr (Check == Checking::checked) {
                validate(view, base::ByteCount::of<T>(), base::Alignment::of<T>());
            }
            return reinterpret_cast<T *>(view.address(offset()));
        }
    }

    T *operator->() const {
        return get();
    }

    T &operator*() const {
        T *target = get();
        if constexpr (Check == Checking::checked) {
            if (target == nullptr) {
                throw InvalidPointer(PointerFault::null_dereference);
            }
        }
        return *target;
    }

    template <class U, Checking Other>
    bool operator==(const SegmentPtr<U, Space, Other> &other) const noexcept {
        return identity() == other.identity();
    }

    template <class U, Checking Other>
    auto operator<=>(const SegmentPtr<U, Space, Other> &other) const noexcept {
        return identity() <=> other.identity();
    }

  private:
    auto identity() const noexcept {
        return std::array<std::uint64_t, 2>{is_null() ? 0 : detail::raw(Space::identity(space_)),
                                            word_};
    }

  private:
    void validate(SegmentView view, base::ByteCount size, base::Alignment alignment) const {
        if (!view.is_known()) {
            throw InvalidPointer(PointerFault::unknown_segment);
        }
        const auto offset = detail::raw(this->offset());
        const auto end = detail::raw(view.end());
        if (offset < detail::raw(view.first_object())) {
            throw InvalidPointer(PointerFault::inside_headers);
        }
        if (offset > end || detail::raw(size) > end - offset) {
            throw InvalidPointer(PointerFault::past_committed_bytes);
        }
        if (reinterpret_cast<std::uintptr_t>(view.address(this->offset())) %
                detail::raw(alignment) !=
            0) {
            throw InvalidPointer(PointerFault::misaligned);
        }
    }
};

namespace detail {
struct PointerAccess {
    template <class T, class Space, Checking Check>
    static auto context(SegmentPtr<T, Space, Check> value) noexcept {
        return value.space_;
    }

    template <class T, class Space, Checking Check>
    static std::uint64_t word(SegmentPtr<T, Space, Check> value) noexcept {
        return value.word_;
    }

    template <class T, class Space, Checking Check = default_check>
    static auto make(typename Space::context *context, std::uint64_t word) noexcept {
        return SegmentPtr<T, Space, Check>(context, word);
    }

    template <class T, class Space, Checking Check>
    static void validate(SegmentPtr<T, Space, Check> pointer, base::ByteCount size,
                         base::Alignment alignment) {
        pointer.validate(Space::view(pointer.space_, pointer.segment()), size, alignment);
    }

    // QSR overlay: the same checks against a view the caller already holds.
    template <class T, class Space, Checking Check>
    static void validate_in(SegmentPtr<T, Space, Check> pointer, const SegmentView &view,
                            base::ByteCount size, base::Alignment alignment) {
        pointer.validate(view, size, alignment);
    }
};
} // namespace detail

template <class T, SegmentSpace Space, class Rule = AnyTarget, Checking Check = default_check>
class StoredSegmentPtr {
    friend struct detail::PointerAccess;
    friend struct store::LayoutAccess;
    template <class, class> friend class StoredFixedRef;
    // Default construction does not overwrite persisted bytes.
    alignas(std::atomic_ref<std::uint64_t>::required_alignment) std::uint64_t word_;
    using Pointer = SegmentPtr<T, Space, Check>;

    auto home() const {
        auto found = Space::locate(this);
        if constexpr (Check == Checking::checked) {
            if (!found) {
                throw InvalidPointer(PointerFault::pointer_in_no_segment);
            }
            if (found->offset < Space::view(found->space, found->segment).first_object()) {
                throw InvalidPointer(PointerFault::pointer_in_no_segment);
            }
        }
        return found;
    }

    Pointer decode(std::uint64_t word) const {
        Rule::template require_type<T>();
        auto found = home();
        if (word == 0) {
            return {};
        }
        Pointer target = detail::PointerAccess::make<T, Space, Check>(found->space, word);
        if constexpr (Check == Checking::checked) {
            static_cast<void>(target.get());
            Rule::template check<Space>(found->space, found->segment, target.segment(),
                                        target.offset(), base::ByteCount::of<T>());
        }
        return target;
    }

    template <class U, Checking Other>
    std::uint64_t encode(SegmentPtr<U, Space, Other> target) const {
        Rule::template require_type<T>();
        auto found = home();
        if (target.is_null()) {
            return 0;
        }
        if constexpr (Check == Checking::checked) {
            if (found->space != detail::PointerAccess::context(target)) {
                throw InvalidPointer(PointerFault::other_space);
            }
            detail::PointerAccess::validate(target, base::ByteCount::of<T>(),
                                            base::Alignment::of<T>());
            Rule::template check<Space>(found->space, found->segment, target.segment(),
                                        target.offset(), base::ByteCount::of<T>());
        }
        return detail::PointerAccess::word(target);
    }

    std::uint64_t read_word(std::memory_order order) const noexcept {
        return detail::wire(
            std::atomic_ref<std::uint64_t>(const_cast<std::uint64_t &>(word_)).load(order));
    }

    // QSR overlay (a): context-carrying decode. The caller supplies the space
    // context it already holds; holder and target checks are the caller's.
    Pointer decode_in(typename Space::context *space, std::uint64_t word) const noexcept {
        Rule::template require_type<T>();
        if (word == 0) {
            return {};
        }
        return detail::PointerAccess::make<T, Space, Check>(space, word);
    }

  public:
    StoredSegmentPtr() = default;
    StoredSegmentPtr(const StoredSegmentPtr &) = delete;
    StoredSegmentPtr &operator=(const StoredSegmentPtr &) = delete;

    Pointer locate(std::memory_order order = std::memory_order_acquire) const {
        return decode(read_word(order));
    }

    T *load(std::memory_order order = std::memory_order_acquire) const {
        return locate(order).get();
    }

    template <class U, Checking Other>
        requires std::is_convertible_v<U *, T *>
    void store(SegmentPtr<U, Space, Other> target,
               std::memory_order order = std::memory_order_release) {
        const auto word = encode(target);
        std::atomic_ref<std::uint64_t>(word_).store(detail::wire(word), order);
    }

    void store(T *target, std::memory_order order = std::memory_order_release) {
        store(Pointer::from_address(target), order);
    }

    Pointer exchange(Pointer target, std::memory_order order = std::memory_order_acq_rel) {
        const auto word = encode(target);
        return decode(detail::wire(
            std::atomic_ref<std::uint64_t>(word_).exchange(detail::wire(word), order)));
    }

    bool compare_exchange(Pointer &expected, Pointer desired,
                          std::memory_order success = std::memory_order_acq_rel,
                          std::memory_order failure = std::memory_order_acquire) {
        auto previous = detail::wire(encode(expected));
        const auto next = detail::wire(encode(desired));
        if (std::atomic_ref<std::uint64_t>(word_).compare_exchange_strong(previous, next, success,
                                                                          failure)) {
            return true;
        }
        expected = decode(detail::wire(previous));
        return false;
    }

    T *operator->() const {
        return load();
    }

    T &operator*() const {
        return *locate();
    }

  private:
    // Provider/layout boundary only: caller has completed holder/target preflight.
    void install_validated(Pointer target) noexcept {
        std::atomic_ref<std::uint64_t>(word_).store(
            detail::wire(detail::PointerAccess::word(target)), std::memory_order_release);
    }

    void clone_validated(const StoredSegmentPtr &source) noexcept {
        std::atomic_ref<std::uint64_t>(word_).store(
            detail::wire(source.read_word(std::memory_order_relaxed)), std::memory_order_relaxed);
    }

    void clone_word(const StoredSegmentPtr &source) noexcept {
        clone_validated(source);
    }

    static_assert(std::atomic_ref<std::uint64_t>::is_always_lock_free);
};
} // namespace gyldan::generations

template <class T, class Space, gyldan::generations::Checking Check>
struct std::hash<gyldan::generations::SegmentPtr<T, Space, Check>> {
    std::size_t
    operator()(const gyldan::generations::SegmentPtr<T, Space, Check> &pointer) const noexcept {
        const auto key = pointer.identity();
        return std::hash<std::uint64_t>{}(key[0]) ^ (std::hash<std::uint64_t>{}(key[1]) << 1);
    }
};

namespace gyldan::base {
template <class T, class Space, generations::Checking Check>
struct holds_no_address<generations::SegmentPtr<T, Space, Check>> : std::false_type {};
} // namespace gyldan::base
