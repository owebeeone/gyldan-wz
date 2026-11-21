#pragma once
#include <concepts>
#include <cstring>
#include <functional>
#include <span>
#include <type_traits>
#include <gyldan/generations/writer.h>
#include <gyldan/store/concepts.h>
#include <gyldan/store/reference.h>
#include <gyldan/qsr_count.h>

namespace gyldan::generations {
template <class T, class S> class FixedRef;
template <class T, class S> class StoredFixedRef;

namespace detail {
// QSR overlay (c): small direct-mapped memo of stable SegmentViews, owned by one
// published or transaction view. Validated by the provider's unmap epoch.
struct ViewCache {
    struct Entry {
        std::uint32_t segment = 0xffffffffu;
        std::byte *base = nullptr;
        std::uint64_t end = 0;
    };
    static constexpr std::size_t size = 16;
    std::array<Entry, size> entries{};
    std::uint64_t epoch = 0;
};
} // namespace detail

template <DatabaseSpace Space = HeapSegments, WriterExclusion Lock = HeapLock,
          Checking Check = default_check>
class GenerationStore {
    using Self = GenerationStore;
    using WriterType = Writer<Space, Lock, Check>;
    using Data = detail::CommitData<Space, Check>;
    Space space_;
    typename detail::LockName<Lock>::type name_{};
    WriterType writer_;
    template <class, class> friend class FixedRef;
    template <class, class> friend class StoredFixedRef;

  public:
    using space_type = Space;
    using pointer_policy = std::integral_constant<Checking, Check>;
    static constexpr Checking checking = Check;
    static constexpr bool sealing_supported = false;
    using byte_count = base::ByteCount;
    using byte_offset = base::ByteOffset;
    using alignment = base::Alignment;
    using transaction_number = store::TransactionNumber;
    using object_type = store::ObjectType;
    template <class T> using fixed_ref = FixedRef<T, Self>;
    template <class T> using stored_fixed_ref = StoredFixedRef<T, Self>;
    template <class T> using pointer = SegmentPtr<T, Space, Check>;

    class published {
        friend class GenerationStore;
        Self *owner_;
        Snapshot<Space, Check> snapshot_;
#if QSR_C
        mutable detail::ViewCache cache_;
#endif

        published(Self *owner, Snapshot<Space, Check> snapshot) noexcept
            : owner_(owner), snapshot_(std::move(snapshot)) {}

      public:
        using store_type = Self;

        Self &owner() const noexcept {
            return *owner_;
        }

        transaction_number number() const noexcept {
            return base::NumberAccess::make<transaction_number>(
                detail::raw(snapshot_.generation()));
        }

        const auto &snapshot() const noexcept {
            return snapshot_;
        }
    };

    class transaction {
        friend class GenerationStore;
        Self *owner_;
        typename WriterType::Commit commit_;
#if QSR_C
        mutable detail::ViewCache cache_;
#endif

        transaction(Self *owner, typename WriterType::Commit commit)
            : owner_(owner), commit_(std::move(commit)) {}

      public:
        using store_type = Self;
        transaction(const transaction &) = delete;
        transaction &operator=(const transaction &) = delete;
        transaction(transaction &&) noexcept = default;
        transaction &operator=(transaction &&) = delete;

        Self &owner() const noexcept {
            return *owner_;
        }

        transaction_number number() const {
            return base::NumberAccess::make<transaction_number>(
                detail::raw(commit_.checked_generation()));
        }

        auto mark() const noexcept {
            return commit_.mark();
        }

        auto base() const {
            return published(owner_, commit_.base());
        }

        const auto &used_ends() const noexcept {
            return commit_.used_ends();
        }

        void rewind(AllocationMark mark) {
            commit_.rewind(mark);
        }

        template <class T = std::byte> auto root(RootSlot slot) const noexcept {
            return commit_.template root<T>(slot);
        }

        template <class T> void set_root(RootSlot slot, fixed_ref<T> ref) {
            commit_.set_root(slot, ref.location());
        }

        template <class Hook> GenerationNumber publish(Hook &&hook) {
            return commit_.publish(std::forward<Hook>(hook));
        }
    };

    class lease_context {
        friend class GenerationStore;
        Self *owner_;
        std::shared_ptr<Data> epoch_;
        pointer<std::byte> location_;
        std::uint64_t revision_;

        lease_context(Self *owner, std::shared_ptr<Data> epoch, pointer<std::byte> location)
            : owner_(owner), epoch_(std::move(epoch)), location_(location),
              revision_(epoch_->revision) {}

      public:
        void validate() const {
            if (epoch_->life.load(std::memory_order_acquire) != CommitState::open) {
                throw store::InvalidReference(store::ReferenceFault::used_after_transaction);
            }
            epoch_->require_mutable();
            if (epoch_->revision != revision_) {
                throw store::InvalidReference(store::ReferenceFault::used_after_transaction);
            }
            if constexpr (Check == Checking::checked) {
                owner_->own(epoch_, location_);
            }
        }

        template <class Value> void validate_assignment(const Value &value) const {
            owner_->validate_value(epoch_, value);
        }

        void assigned(const void *) const noexcept {}
    };

    explicit GenerationStore(SegmentSize capacity = SegmentSize::standard())
        requires NamedExclusion<Lock>
        : space_(Space::database(capacity)), writer_(space_, name_, capacity) {}

    GenerationStore(Space space, const typename detail::LockName<Lock>::type &name)
        requires NamedExclusion<Lock>
        : space_(std::move(space)), name_(name),
          writer_(space_, name_, Space::capacity(space_.context_handle())) {}

    GenerationStore(Space space, Lock &held)
        : space_(std::move(space)),
          writer_(space_, held, Space::capacity(space_.context_handle())) {}

    GenerationStore(const GenerationStore &) = delete;
    GenerationStore &operator=(const GenerationStore &) = delete;

    transaction begin() {
        return {this, writer_.begin()};
    }

    transaction begin_from(const Checkpoint &checkpoint) {
        return {this, writer_.begin_from(checkpoint)};
    }

    published latest() const {
        return {const_cast<Self *>(this), writer_.latest()};
    }

    // The caller validates certificate ownership and journal provenance.
    // Binding cached metadata performs no original-descriptor admission.
    published published_from_checkpoint(const Checkpoint &checkpoint) const {
        return {const_cast<Self *>(this),
                Snapshot<Space, Check>::from_checkpoint(space_, checkpoint)};
    }

    published publish(transaction &&tx) {
        return publish(std::move(tx), [] {});
    }

    template <class Hook> published publish(transaction &&tx, Hook &&hook) {
        check_owner(tx);
        tx.commit_.publish([&] {
            // An owner may prepare an immutable return view in another context
            // before its durability hook. The candidate must remain private
            // until publish returns successfully; it is not yet visible.
            if constexpr (std::invocable<Hook, const published &>) {
                const auto candidate = published(this, tx.commit_.publication_result());
                std::invoke(std::forward<Hook>(hook), candidate);
            } else {
                std::invoke(std::forward<Hook>(hook));
            }
        });
        static_assert(std::is_nothrow_copy_constructible_v<Snapshot<Space, Check>>);
        return published(this, tx.commit_.publication_result());
    }

    void abandon(transaction &&tx) {
        check_owner(tx);
        tx.commit_.abandon();
    }

    Space &space() noexcept {
        return space_;
    }

    const Space &space() const noexcept {
        return space_;
    }

    byte_count largest_object() const noexcept {
        return byte_count::bytes(detail::raw(Space::capacity(space_.context_handle())) - 8192);
    }

    template <class View> fixed_ref<std::byte> root(const View &view, RootSlot slot) const {
        check_owner(view);
        if constexpr (std::same_as<View, transaction>) {
            return fixed_ref<std::byte>(view.commit_.template root<std::byte>(slot));
        } else {
            return fixed_ref<std::byte>(view.snapshot_.template root<std::byte>(slot));
        }
    }

  private:
    template <class T> static constexpr object_type type_of() noexcept {
        if constexpr (requires { T::store_type; }) {
            return T::store_type;
        } else {
            return object_type::none();
        }
    }

    template <class View> void check_owner(const View &view) const {
        if (view.owner_ != this) {
            throw store::InvalidTransaction(store::TransactionFault::wrong_store);
        }
        if constexpr (std::same_as<View, transaction>) {
            static_cast<void>(view.number());
        }
    }

    template <class View> AllocationMark mark_of(const View &view) const {
        check_owner(view);
        if constexpr (std::same_as<View, transaction>) {
            return view.commit_.mark();
        } else {
            return view.snapshot_.allocation_mark();
        }
    }

    detail::AllocationHeader *header(pointer<std::byte> location) const {
        auto view = Space::view(detail::PointerAccess::context(location), location.segment());
        const auto offset = detail::raw(location.offset());
        const auto end = detail::raw(view.end());
        if (!view.is_known() ||
            offset < detail::raw(view.first_object()) + sizeof(detail::AllocationHeader) ||
            offset >= end || offset % 8 != 0) {
            throw store::InvalidReference(store::ReferenceFault::no_object);
        }
        auto *metadata = std::launder(reinterpret_cast<detail::AllocationHeader *>(
            view.base() + offset - sizeof(detail::AllocationHeader)));
        if (metadata->kind.value() != detail::allocation_kind) {
            throw base::Damaged(base::Damage::unknown_kind);
        }
        if (metadata->size.value() > end - offset) {
            throw base::Damaged(base::Damage::cut_short);
        }
        return metadata;
    }

    // QSR overlay: header() against a view the caller already holds (same checks, same order).
    detail::AllocationHeader *header_in(pointer<std::byte> location, const SegmentView &view) const {
        const auto offset = detail::raw(location.offset());
        const auto end = detail::raw(view.end());
        if (!view.is_known() ||
            offset < detail::raw(view.first_object()) + sizeof(detail::AllocationHeader) ||
            offset >= end || offset % 8 != 0) {
            throw store::InvalidReference(store::ReferenceFault::no_object);
        }
        auto *metadata = std::launder(reinterpret_cast<detail::AllocationHeader *>(
            view.base() + offset - sizeof(detail::AllocationHeader)));
        if (metadata->kind.value() != detail::allocation_kind) {
            throw base::Damaged(base::Damage::unknown_kind);
        }
        if (metadata->size.value() > end - offset) {
            throw base::Damaged(base::Damage::cut_short);
        }
        return metadata;
    }

    // QSR overlay: the SegmentView for (context, segment). With (c) a per-view
    // memo answers for stable segments; otherwise Space::view as today.
    template <class View>
    SegmentView segment_view(const View &view, typename Space::context *context,
                             SegmentNumber segment) const {
#if QSR_C
        if constexpr (requires { Space::view_epoch(context); }) {
            if (segment != SegmentNumber::control() && Space::view_cache_enabled(context)) {
                auto &cache = view.cache_;
                const auto epoch = Space::view_epoch(context);
                if (cache.epoch != epoch) {
                    cache.entries = {};
                    cache.epoch = epoch;
                }
                const auto number = std::uint32_t{detail::raw(segment)};
                auto &entry = cache.entries[number % detail::ViewCache::size];
                if (entry.segment == number) {
                    QSR_INC(cache_hits);
                    return SegmentView::bounded(entry.base, base::ByteOffset::at(entry.end));
                }
                QSR_INC(cache_misses);
                auto fresh = Space::view(context, segment);
                if (Space::stable_view(context, fresh)) {
                    entry = {number, fresh.base(), detail::raw(fresh.end())};
                }
                return fresh;
            }
        }
#endif
        static_cast<void>(view);
        return Space::view(context, segment);
    }

    void visible(pointer<std::byte> location, byte_count size, AllocationMark mark) const {
        if (detail::PointerAccess::context(location) != space_.context_handle()) {
            throw store::InvalidReference(store::ReferenceFault::wrong_transaction);
        }
        if (location.segment() != SegmentNumber::control() &&
            (location.segment() > mark.segment() ||
             (location.segment() == mark.segment() &&
              (location.offset() > mark.next_free() ||
               detail::raw(size) >
                   detail::raw(mark.next_free()) - detail::raw(location.offset()))))) {
            throw store::InvalidReference(store::ReferenceFault::no_object);
        }
    }

    void own_in(const std::shared_ptr<Data> &data, pointer<std::byte> location,
                const SegmentView &view) const {
        auto *metadata = header_in(location, view);
        visible(location, byte_count::bytes(metadata->size.value()), data->allocator.mark());
        auto floor = data->allocator.floor();
        if (metadata->generation.value() != detail::raw(data->generation()) ||
            location.segment() == SegmentNumber::control() ||
            location.segment() < floor.segment() ||
            (location.segment() == floor.segment() && location.offset() < floor.next_free())) {
            throw store::InvalidReference(store::ReferenceFault::holder_not_own);
        }
    }

    void own(const std::shared_ptr<Data> &data, pointer<std::byte> location) const {
        auto *metadata = header(location);
        visible(location, byte_count::bytes(metadata->size.value()), data->allocator.mark());
        auto floor = data->allocator.floor();
        if (metadata->generation.value() != detail::raw(data->generation()) ||
            location.segment() == SegmentNumber::control() ||
            location.segment() < floor.segment() ||
            (location.segment() == floor.segment() && location.offset() < floor.next_free())) {
            throw store::InvalidReference(store::ReferenceFault::holder_not_own);
        }
    }

#if QSR_B
    // QSR overlay (b): resolve that computes the SegmentView once and returns it.
    template <class T, class View>
    std::pair<detail::AllocationHeader *, SegmentView>
    resolve_in(fixed_ref<T> ref, const View &view, bool exact = true) const {
        static_assert(base::StoreObject<T>);
        QSR_INC(resolves);
        check_owner(view);
        auto location = ref.location_.template as<std::byte>();
        if constexpr (Check == Checking::checked) {
            if (detail::PointerAccess::context(location) != space_.context_handle()) {
                throw store::InvalidReference(store::ReferenceFault::wrong_transaction);
            }
            visible(location, byte_count::bytes(1), mark_of(view));
        }
        const auto segment =
            segment_view(view, detail::PointerAccess::context(location), location.segment());
        auto *metadata = header_in(location, segment);
        if constexpr (Check == Checking::checked) {
            visible(location, byte_count::bytes(metadata->size.value()), mark_of(view));
            if (metadata->valid.value() != 1) {
                throw store::InvalidReference(store::ReferenceFault::no_object);
            }
            if (exact && metadata->type.value() != detail::raw(type_of<T>())) {
                throw store::InvalidReference(store::ReferenceFault::other_type);
            }
            if (exact && metadata->size.value() != sizeof(T)) {
                throw store::InvalidReference(store::ReferenceFault::other_size);
            }
            if (metadata->alignment.value() < alignof(T)) {
                throw store::InvalidReference(store::ReferenceFault::other_alignment);
            }
        }
        return {metadata, segment};
    }

    // The address SegmentPtr::get() would return, from the same view (checked: same validate()).
    template <class T> T *address_in(pointer<T> location, const SegmentView &segment) const {
        if constexpr (Check == Checking::checked) {
            detail::PointerAccess::validate_in(location, segment, base::ByteCount::of<T>(),
                                               base::Alignment::of<T>());
        }
        return reinterpret_cast<T *>(segment.address(location.offset()));
    }
#endif

    template <class T, class View>
    auto resolve(fixed_ref<T> ref, const View &view, bool exact = true) const {
        static_assert(base::StoreObject<T>);
        QSR_INC(resolves);
        check_owner(view);
        auto location = ref.location_.template as<std::byte>();
        if constexpr (Check == Checking::checked) {
            if (detail::PointerAccess::context(location) != space_.context_handle()) {
                throw store::InvalidReference(store::ReferenceFault::wrong_transaction);
            }
            visible(location, byte_count::bytes(1), mark_of(view));
        }
        auto *metadata = header(location);
        if constexpr (Check == Checking::checked) {
            visible(location, byte_count::bytes(metadata->size.value()), mark_of(view));
            if (metadata->valid.value() != 1) {
                throw store::InvalidReference(store::ReferenceFault::no_object);
            }
            if (exact && metadata->type.value() != detail::raw(type_of<T>())) {
                throw store::InvalidReference(store::ReferenceFault::other_type);
            }
            if (exact && metadata->size.value() != sizeof(T)) {
                throw store::InvalidReference(store::ReferenceFault::other_size);
            }
            if (metadata->alignment.value() < alignof(T)) {
                throw store::InvalidReference(store::ReferenceFault::other_alignment);
            }
        }
        return metadata;
    }

    template <class T, class View> const T *read(fixed_ref<T> ref, const View &view) const {
        if constexpr (Check == Checking::unchecked) {
            return ref.location_.get();
        } else {
            if (ref.is_null()) {
                check_owner(view);
                return nullptr;
            }
#if QSR_B
            const auto resolved = resolve_in(ref, view);
            return address_in(ref.location_, resolved.second);
#else
            static_cast<void>(resolve(ref, view));
            return ref.location_.get();
#endif
        }
    }

    template <class T> auto write(fixed_ref<T> ref, transaction &tx) {
        check_owner(tx);
        tx.commit_.context()->require_mutable();
        if (ref.is_null()) {
            throw store::InvalidReference(store::ReferenceFault::null_reference);
        }
#if QSR_B
        const auto resolved = resolve_in(ref, tx);
        T *address = nullptr;
        if constexpr (Check == Checking::checked) {
            own_in(tx.commit_.context(), ref.location_.template as<std::byte>(), resolved.second);
            address = address_in(ref.location_, resolved.second);
        } else {
            address = ref.location_.get();
        }
        return store::LeaseAccess::object<T, Self>(
            {this, tx.commit_.context(), ref.location_.template as<std::byte>()}, address);
#else
        static_cast<void>(resolve(ref, tx));
        if constexpr (Check == Checking::checked) {
            own(tx.commit_.context(), ref.location_.template as<std::byte>());
        }
        return store::LeaseAccess::object<T, Self>(
            {this, tx.commit_.context(), ref.location_.template as<std::byte>()},
            ref.location_.get());
#endif
    }

    template <class T, class Initialise> auto create(transaction &tx, Initialise &&initialize) {
        static_assert(base::StoreObject<T>);
        check_owner(tx);
        auto data = tx.commit_.context();
        data->require_mutable();
        auto bytes = data->allocator.allocate(byte_count::of<T>(), alignment::of<T>(),
                                              data->generation(), type_of<T>());
        auto *metadata = header(bytes.pointer);
        metadata->valid = std::uint64_t{0};
        store::ObjectLayout<T, Self>::construct(store::LayoutAccess::memory<T>(bytes.address));
        std::invoke(std::forward<Initialise>(initialize),
                    *std::launder(reinterpret_cast<T *>(bytes.address)));
        metadata->valid = std::uint64_t{1};
        return store::Created<fixed_ref<T>, T, Self>{
            fixed_ref<T>(bytes.pointer.template as<T>()),
            store::LeaseAccess::object<T, Self>(
                {this, data, bytes.pointer}, std::launder(reinterpret_cast<T *>(bytes.address)))};
    }

    template <class T> auto copy(transaction &tx, const T &source) {
        static_assert(base::StoreObject<T>);
        check_owner(tx);
        auto origin = Space::locate(std::addressof(source));
        if (origin && origin->space != space_.context_handle()) {
            throw store::InvalidReference(store::ReferenceFault::wrong_transaction);
        }
        auto data = tx.commit_.context();
        data->require_mutable();
        auto bytes = data->allocator.allocate(byte_count::of<T>(), alignment::of<T>(),
                                              data->generation(), type_of<T>());
        auto *metadata = header(bytes.pointer);
        metadata->valid = std::uint64_t{0};
        // Trivially-copyable does not imply implicit lifetime when every copy
        // and move constructor is deleted. Establish such a target explicitly
        // before a default layout's memcpy. Nontrivial field layouts own their
        // construction/clone route; eligible trivial copy/move types already
        // have the implicit-lifetime route used by the store default layout.
        if constexpr (std::is_trivially_copyable_v<T> &&
                      !std::is_trivially_copy_constructible_v<T> &&
                      !std::is_trivially_move_constructible_v<T>) {
            store::ObjectLayout<T, Self>::construct(store::LayoutAccess::memory<T>(bytes.address));
        }
        store::ObjectLayout<T, Self>::clone(store::LayoutAccess::memory<T>(bytes.address), source);
        metadata->valid = std::uint64_t{1};
        return store::Created<fixed_ref<T>, T, Self>{
            fixed_ref<T>(bytes.pointer.template as<T>()),
            store::LeaseAccess::object<T, Self>(
                {this, data, bytes.pointer}, std::launder(reinterpret_cast<T *>(bytes.address)))};
    }

    store::AllocatedBytes<Self> allocate(transaction &tx, byte_count size, alignment align) {
        check_owner(tx);
        auto bytes = tx.commit_.allocate(size, align);
        return {fixed_ref<std::byte>(bytes.pointer),
                store::LeaseAccess::bytes<Self>(
                    {this, tx.commit_.context(), bytes.pointer},
                    {bytes.address, static_cast<std::size_t>(detail::raw(size))}),
                size};
    }

    template <class View>
    std::span<const std::byte> read_bytes(fixed_ref<std::byte> ref, const View &view) const {
        if (ref.is_null()) {
            check_owner(view);
            return {};
        }
#if QSR_B
        const auto resolved = resolve_in(ref, view, false);
        const std::byte *address = nullptr;
        if constexpr (Check == Checking::checked) {
            address = address_in(ref.location_, resolved.second);
        } else {
            address = ref.location_.get();
        }
        return {address, static_cast<std::size_t>(resolved.first->size.value())};
#else
        auto *metadata = resolve(ref, view, false);
        return {ref.location_.get(), static_cast<std::size_t>(metadata->size.value())};
#endif
    }

    auto write_bytes(fixed_ref<std::byte> ref, transaction &tx) {
        check_owner(tx);
        tx.commit_.context()->require_mutable();
        if (ref.is_null()) {
            throw store::InvalidReference(store::ReferenceFault::null_reference);
        }
#if QSR_B
        const auto resolved = resolve_in(ref, tx, false);
        std::byte *address = nullptr;
        if constexpr (Check == Checking::checked) {
            own_in(tx.commit_.context(), ref.location_, resolved.second);
            address = address_in(ref.location_, resolved.second);
        } else {
            address = ref.location_.get();
        }
        return store::LeaseAccess::bytes<Self>(
            {this, tx.commit_.context(), ref.location_},
            {address, static_cast<std::size_t>(resolved.first->size.value())});
#else
        auto *metadata = resolve(ref, tx, false);
        if constexpr (Check == Checking::checked) {
            own(tx.commit_.context(), ref.location_);
        }
        return store::LeaseAccess::bytes<Self>(
            {this, tx.commit_.context(), ref.location_},
            {ref.location_.get(), static_cast<std::size_t>(metadata->size.value())});
#endif
    }

    template <class View>
    void validate_holder(const View &view, const void *field, byte_count size, bool writing) const {
        if constexpr (Check == Checking::checked) {
            static_cast<void>(validate_holder_located(view, field, size, writing));
        }
    }

    // Checked holder validation that hands back what it located (QSR overlay (a)).
    template <class View>
    auto validate_holder_located(const View &view, const void *field, byte_count size,
                                 bool writing) const {
        static_assert(Check == Checking::checked);
        {
            QSR_INC(holder_checks);
            check_owner(view);
            auto found = Space::locate(field);
            if (!found || found->space != space_.context_handle()) {
                throw store::InvalidReference(store::ReferenceFault::holder_not_own);
            }
            visible(detail::PointerAccess::make<std::byte, Space, Check>(
                        found->space, (std::uint64_t{detail::raw(found->segment)} << 48) |
                                          detail::raw(found->offset)),
                    size, mark_of(view));
#if QSR_C
            detail::AllocationHeader *metadata = nullptr;
            if constexpr (requires {
                              Space::allocation_at_in(found->space, found->segment, found->offset,
                                                      SegmentView{});
                          }) {
                metadata = found->segment == SegmentNumber::control()
                               ? Space::allocation_at(found->space, found->segment, found->offset)
                               : Space::allocation_at_in(
                                     found->space, found->segment, found->offset,
                                     segment_view(view, found->space, found->segment));
            } else {
                metadata = Space::allocation_at(found->space, found->segment, found->offset);
            }
#else
            auto *metadata = Space::allocation_at(found->space, found->segment, found->offset);
#endif
            if (metadata == nullptr || metadata->kind.value() != detail::allocation_kind) {
                throw store::InvalidReference(store::ReferenceFault::holder_not_own);
            }
            const auto payload =
                reinterpret_cast<std::uintptr_t>(metadata) + sizeof(detail::AllocationHeader);
            const auto address = reinterpret_cast<std::uintptr_t>(field);
            if (address < payload || address - payload > metadata->size.value() ||
                detail::raw(size) > metadata->size.value() - (address - payload)) {
                throw store::InvalidReference(store::ReferenceFault::holder_not_own);
            }
            auto target = detail::PointerAccess::make<std::byte, Space, Check>(
                found->space, (std::uint64_t{detail::raw(found->segment)} << 48) |
                                  (detail::raw(found->offset) - (address - payload)));
            visible(target, byte_count::bytes(metadata->size.value()), mark_of(view));
            if (writing) {
                if constexpr (std::same_as<View, transaction>) {
                    view.commit_.context()->require_mutable();
#if QSR_B
                    own_in(view.commit_.context(), target,
                           segment_view(view, found->space, found->segment));
#else
                    own(view.commit_.context(), target);
#endif
                } else {
                    throw store::InvalidReference(store::ReferenceFault::holder_not_own);
                }
            }
            return *found;
        }
    }

    // QSR overlay (a): checked target validation of a decoded stored word; the
    // same validate() that decode()'s discarded target.get() performs.
    template <class T, class View>
    void validate_decoded(const View &view, pointer<T> target) const {
        static_assert(Check == Checking::checked);
        detail::PointerAccess::validate_in(
            target,
            segment_view(view, detail::PointerAccess::context(target), target.segment()),
            base::ByteCount::of<T>(), base::Alignment::of<T>());
    }

    template <class Value> void validate_value(const std::shared_ptr<Data> &, const Value &) const {
        static_assert(base::PlainValue<Value>);
    }

    template <class T> void validate_target(const transaction &tx, fixed_ref<T> value) const {
        check_owner(tx);
        validate_value(tx.commit_.context(), value);
    }

    template <class T>
    void validate_value(const std::shared_ptr<Data> &data, fixed_ref<T> value) const {
        if (value.is_null()) {
            return;
        }
        if constexpr (Check == Checking::checked) {
            if (detail::PointerAccess::context(value.location_) != space_.context_handle()) {
                throw store::InvalidReference(store::ReferenceFault::wrong_transaction);
            }
            auto *metadata = header(value.location_.template as<std::byte>());
            visible(value.location_.template as<std::byte>(),
                    byte_count::bytes(metadata->size.value()), data->allocator.mark());
            if (metadata->valid.value() != 1) {
                throw store::InvalidReference(store::ReferenceFault::no_object);
            }
        }
    }
};

template <class T, class S> class FixedRef {
    template <DatabaseSpace, WriterExclusion, Checking> friend class GenerationStore;
    template <class, class> friend class FixedRef;
    template <class, class> friend class StoredFixedRef;
    typename S::template pointer<T> location_;

    explicit FixedRef(typename S::template pointer<T> location) noexcept : location_(location) {}

  public:
    using store_type = S;
    using object = T;
    FixedRef() noexcept = default;

    static FixedRef null() noexcept {
        return {};
    }

    bool is_null() const noexcept {
        return location_.is_null();
    }

    auto location() const noexcept {
        return location_;
    }

    template <class U> FixedRef<U, S> as() const noexcept {
        return FixedRef<U, S>(location_.template as<U>());
    }

    friend bool operator==(const FixedRef &, const FixedRef &) = default;

    template <class View> const T *read(const View &view) const {
        return view.owner().template read<T>(*this, view);
    }

    auto write(typename S::transaction &tx) const {
        return tx.owner().template write<T>(*this, tx);
    }

    template <class Initialize>
    static auto create(typename S::transaction &tx, Initialize &&initialize) {
        return tx.owner().template create<T>(tx, std::forward<Initialize>(initialize));
    }

    static auto create(typename S::transaction &tx) {
        return create(tx, [](T &) {});
    }

    static auto copy(typename S::transaction &tx, const T &source) {
        return tx.owner().template copy<T>(tx, source);
    }

    static auto allocate(typename S::transaction &tx, typename S::byte_count size,
                         typename S::alignment alignment)
        requires std::same_as<T, std::byte>
    {
        return tx.owner().allocate(tx, size, alignment);
    }

    template <class View>
    auto read_bytes(const View &view) const
        requires std::same_as<T, std::byte>
    {
        return view.owner().read_bytes(*this, view);
    }

    auto write_bytes(typename S::transaction &tx) const
        requires std::same_as<T, std::byte>
    {
        return tx.owner().write_bytes(*this, tx);
    }
};

template <class T, class S> class StoredFixedRef {
    friend struct store::LayoutAccess;
    template <class, class> friend class store::PreparedWrite;
    StoredSegmentPtr<T, typename S::space_type, AnyTarget, S::checking> pointer_;

    void clone_word(const StoredFixedRef &source) noexcept {
        pointer_.clone_validated(source.pointer_);
    }

    void install(const FixedRef<T, S> &value) noexcept {
        pointer_.install_validated(value.location_);
    }

  public:
    using value_type = FixedRef<T, S>;
    StoredFixedRef() = default;
    StoredFixedRef(const StoredFixedRef &) = delete;
    StoredFixedRef &operator=(const StoredFixedRef &) = delete;

    template <class View> auto load(const View &view) const {
        QSR_INC(stored_loads);
#if QSR_A
        if constexpr (S::checking == Checking::checked) {
            const auto found = view.owner().validate_holder_located(
                view, this, base::ByteCount::of<StoredFixedRef>(), false);
            const auto target =
                pointer_.decode_in(found.space, pointer_.read_word(std::memory_order_acquire));
            if (!target.is_null()) {
                view.owner().validate_decoded(view, target);
            }
            return FixedRef<T, S>(target);
        } else {
            return FixedRef<T, S>(pointer_.decode_in(view.owner().space_.context_handle(),
                                                     pointer_.read_word(std::memory_order_acquire)));
        }
#else
        view.owner().validate_holder(view, this, base::ByteCount::of<StoredFixedRef>(), false);
        return FixedRef<T, S>(pointer_.locate());
#endif
    }

    void store(typename S::transaction &tx, FixedRef<T, S> value) {
        tx.owner().validate_holder(tx, this, base::ByteCount::of<StoredFixedRef>(), true);
        tx.owner().validate_target(tx, value);
        install(value);
    }

    void clear(typename S::transaction &tx) {
        store(tx, FixedRef<T, S>::null());
    }

    template <class View> const T *read(const View &view) const {
        return load(view).read(view);
    }

    auto write(typename S::transaction &tx) const {
        return load(tx).write(tx);
    }
};

using HeapStore = GenerationStore<>;
using UncheckedHeapStore = GenerationStore<HeapSegments, HeapLock, Checking::unchecked>;
} // namespace gyldan::generations

namespace gyldan::store {
template <class T, class S>
struct RuntimeReferenceFamily<generations::FixedRef<T, S>> : std::true_type {};

template <class T, class S> struct FieldValue<generations::StoredFixedRef<T, S>> {
    using type = generations::FixedRef<T, S>;
};

template <class T, class Owner, class S>
    requires std::same_as<generations::FixedRef<T, Owner>, typename S::template fixed_ref<T>>
struct ValueBinding<generations::FixedRef<T, Owner>, S> {
    using held = typename S::template stored_fixed_ref<T>;
    using read = generations::FixedRef<T, Owner>;

    template <class View> static read read_value(const View &view, const held &value) {
        return value.load(view);
    }
};
} // namespace gyldan::store

namespace gyldan::base {
template <class T, class S>
struct holds_no_address<generations::FixedRef<T, S>> : std::false_type {};
} // namespace gyldan::base
