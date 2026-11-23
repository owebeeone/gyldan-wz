#pragma once
#include <algorithm>
#include <compare>
#include <cstring>
#include <span>
#include <gyldan/bplus_tree/binding.h>
#include <gyldan/srm_count.h>

namespace gyldan::bplus_tree {
using KeyView = std::span<const std::byte>;

namespace detail {
inline constexpr std::uint64_t byte_key_tag = 0x6270746279746573ULL;
inline constexpr std::size_t key_header_size = sizeof(Word) * 2;

template <class B, class Context>
KeyView key_bytes(const Context &context, typename B::Ref key, std::uint64_t tag) {
    SRM_INC(key_read);
    if (key.is_null()) {
        damaged();
    }
    const auto bytes = checked_target([&] { return key.read_bytes(context.storage()); });
    if (bytes.size() < key_header_size) {
        damaged();
    }
    Word kind{}, length{};
    std::memcpy(&kind, bytes.data(), sizeof(kind));
    std::memcpy(&length, bytes.data() + sizeof(kind), sizeof(length));
    if (kind.value() != tag || length.value() != bytes.size() - key_header_size) {
        damaged();
    }
    return bytes.subspan(key_header_size);
}

template <class B>
typename B::Ref store_key(typename B::Store::transaction &tx, KeyView key, std::uint64_t tag) {
    const auto maximum = base::NumberAccess::raw(tx.owner().largest_object());
    if (maximum < key_header_size || key.size() > maximum - key_header_size) {
        throw store::AllocationRefused(store::AllocationFault::too_large);
    }
    auto made = B::Ref::allocate(tx, base::ByteCount::bytes(key_header_size + key.size()),
                                 base::Alignment::word());
    made.object.with_bytes([&](std::span<std::byte> output) {
        const Word kind(tag), length(key.size());
        std::memcpy(output.data(), &kind, sizeof(kind));
        std::memcpy(output.data() + sizeof(kind), &length, sizeof(length));
        if (!key.empty()) {
            std::memcpy(output.data() + key_header_size, key.data(), key.size());
        }
    });
    return made.ref;
}

inline std::strong_ordering byte_order(KeyView left, KeyView right) noexcept {
    const auto length = std::min(left.size(), right.size());
    const auto result = length == 0 ? 0 : std::memcmp(left.data(), right.data(), length);
    if (result < 0) {
        return std::strong_ordering::less;
    }
    if (result > 0) {
        return std::strong_ordering::greater;
    }
    return left.size() <=> right.size();
}
} // namespace detail
template <class B, class Capacity> class InternPool;

template <class B> class CanonicalKey {
    template <class, class> friend class InternPool;
    typename B::Ref key_;
    std::shared_ptr<const typename B::Identity> domain_;
    std::shared_ptr<const typename B::Admission> admission_;

    CanonicalKey(typename B::Ref key, std::shared_ptr<const typename B::Identity> domain,
                 std::shared_ptr<const typename B::Admission> admission)
        : key_(std::move(key)), domain_(std::move(domain)), admission_(std::move(admission)) {}

  public:
    ~CanonicalKey() {}

    CanonicalKey(const CanonicalKey &) = default;
    CanonicalKey &operator=(const CanonicalKey &) = default;

    template <class Context> typename B::Ref reference(const Context &context) const {
        if (domain_.get() != context.domain()) {
            throw InvalidTreeUse(TreeFault::foreign_domain);
        }
        if (admission_->state == B::AdmissionState::failed) {
            throw InvalidTreeUse(TreeFault::failed_operation);
        }
        if (admission_->state == B::AdmissionState::preparing) {
            if constexpr (requires { context.admission(); }) {
                if (context.admission().get() != admission_.get()) {
                    throw InvalidTreeUse(TreeFault::failed_operation);
                }
            } else {
                throw InvalidTreeUse(TreeFault::failed_operation);
            }
        }
        // An escaped abandoned runtime handle is caller misuse, whereas a bad
        // target reached through a stored field is damaged persistent content.
        static_cast<void>(key_.read_bytes(context.storage()));
        static_cast<void>(detail::key_bytes<B>(context, key_, detail::byte_key_tag));
        return key_;
    }

    friend bool operator==(const CanonicalKey &left, const CanonicalKey &right) {
        return left.key_ == right.key_ && left.domain_ == right.domain_;
    }
};

template <class B> struct DirectByteKeys {
    using Probe = KeyView;
    using InsertKey = KeyView;
    using View = KeyView;
    static constexpr std::uint64_t tag = 0x6270746469726563ULL;

    template <class Context> static View view(const Context &context, typename B::Ref held) {
        return detail::key_bytes<B>(context, held, detail::byte_key_tag);
    }

    template <class Context>
    static auto order(const Context &context, Probe probe, typename B::Ref held) {
        return detail::byte_order(probe, view(context, held));
    }

    template <class Context> static Probe probe(const Context &, InsertKey key) {
        return key;
    }

    template <class Operation> static typename B::Ref prepare(Operation &operation, InsertKey key) {
        return detail::store_key<B>(operation.storage(), key, detail::byte_key_tag);
    }
};

template <class B> struct AdoptedByteKeys : DirectByteKeys<B> {
    using InsertKey = CanonicalKey<B>;
    static constexpr std::uint64_t tag = 0x62707461646f7074ULL;

    template <class Context> static KeyView probe(const Context &context, const InsertKey &key) {
        return DirectByteKeys<B>::view(context, key.reference(context));
    }

    template <class Operation>
    static typename B::Ref prepare(Operation &operation, const InsertKey &key) {
        return key.reference(operation);
    }
};
} // namespace gyldan::bplus_tree
