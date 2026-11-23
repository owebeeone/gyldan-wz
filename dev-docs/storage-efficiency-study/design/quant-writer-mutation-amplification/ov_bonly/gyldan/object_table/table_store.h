#pragma once
#include <atomic>
#include <cstring>
#include <limits>
#include <memory>
#include <span>
#include <vector>
#include <gyldan/object_table/detail/address_index.h>
#include <gyldan/object_table/detail/layout.h>
#include <gyldan/object_table/reference.h>
#include <gyldan/radix_map/radix_map.h>
#include <qwm_count.h>

namespace gyldan::object_table {
template <store::AllocationStore Base, store::Checking Check = store::Checking::checked,
          class Id = ObjectId>
class TableStore {
    using Self = TableStore;
    using Bytes = typename Base::template fixed_ref<std::byte>;
    using Encoded = typename Base::template stored_fixed_ref<std::byte>;
    using MapType = radix_map::RadixMap<Base, Id, Bytes>;
    using Header = detail::Header;
    template <class T> using Envelope = detail::Envelope<T, Self>;
    enum class Life { open, published, abandoned };

    struct Epoch {
        typename Base::transaction *base;
        typename Base::transaction_number number;
        const typename MapType::Root *root = nullptr;
        std::atomic<Life> life{Life::open};

        Epoch(typename Base::transaction &tx) : base(&tx), number(tx.number()) {}
    };
    template <class, class> friend class FixedRef;
    using fixed_origin = std::shared_ptr<const Epoch>;

    struct Access {
        std::uintptr_t first = 0;
        std::size_t size = 0;
        std::shared_ptr<Epoch> epoch;
        std::atomic<bool> valid{true};
        Id id = Id::null();
        Bytes location{};
    };

    Base *base_;
    detail::AddressIndex<Access> addresses_;
    std::vector<std::unique_ptr<Access>> access_;

  public:
    static constexpr store::Checking checking = Check;
    using base_store = Base;
    using object_id = Id;
    using byte_count = typename Base::byte_count;
    using byte_offset = typename Base::byte_offset;
    using alignment = typename Base::alignment;
    using transaction_number = typename Base::transaction_number;
    using object_type = typename Base::object_type;
    template <class T> using ref = CopiedRef<T, Self>;
    template <class T> using fixed_ref = FixedRef<T, Self>;
    template <class T> using stored_ref = StoredRef<T, Self, true>;
    template <class T> using stored_fixed_ref = StoredRef<T, Self, false>;
    using Map = MapType;

    struct TableState {
        typename Map::Root root{};
        Id next = Id::first();
        friend bool operator==(const TableState &, const TableState &) noexcept = default;
    };

    class StoredTableState {
        typename Map::StoredRoot root_;
        detail::Word next_{};
        friend struct store::LayoutAccess;

        void clone_word(const StoredTableState &from) noexcept {
            store::LayoutAccess::clone_field(root_, from.root_);
            next_ = from.next_;
        }

      public:
        StoredTableState() noexcept = default;
        StoredTableState(const StoredTableState &) = delete;
        StoredTableState &operator=(const StoredTableState &) = delete;

        template <class View> TableState load(const View &view) const {
            const auto root = root_.load(view);
            const auto raw = next_.value();
            if (raw > std::numeric_limits<typename Id::representation>::max()) {
                throw base::Damaged(base::Damage::invalid_value);
            }
            const auto next =
                raw == 0 && root.is_unallocated()
                    ? Id::first()
                    : base::NumberAccess::make<Id>(static_cast<typename Id::representation>(raw));
            return {root, next};
        }

        void store(typename Base::transaction &tx, const TableState &state) {
            if constexpr (requires {
                              tx.owner().validate_holder(
                                  tx, this, base::ByteCount::of<StoredTableState>(), true);
                          }) {
                tx.owner().validate_holder(tx, this, base::ByteCount::of<StoredTableState>(), true);
            }
            root_.store(tx, state.root);
            next_ = base::NumberAccess::raw(state.next);
        }
    };

    class transaction {
        friend class TableStore;
        Self *owner_;
        std::unique_ptr<typename Base::transaction> owned_;
        std::shared_ptr<Epoch> epoch_;
        TableState state_;
        mutable typename detail::AddressIndex<Access>::Cache resolution_;

        void open() const {
            if (!epoch_ || epoch_->life.load(std::memory_order_acquire) != Life::open) {
                throw store::InvalidReference(store::ReferenceFault::used_after_transaction);
            }
            try {
                static_cast<void>(epoch_->base->number());
            } catch (const store::InvalidTransaction &) {
                throw store::InvalidReference(store::ReferenceFault::used_after_transaction);
            }
        }

      public:
        using store_type = Self;

        transaction(Self &owner, typename Base::transaction &base, TableState state = {})
            : owner_(&owner), epoch_(std::make_shared<Epoch>(base)), state_(state),
              resolution_(owner.addresses_) {
            if (&base.owner() != owner.base_) {
                throw store::InvalidTransaction(store::TransactionFault::wrong_store);
            }
            epoch_->root = &state_.root;
        }

        // Convenience ownership for test worlds; production can borrow its
        // owner's already-open base transaction through the constructor above.
        transaction(Self &owner, std::unique_ptr<typename Base::transaction> base, TableState state)
            : transaction(owner, *base, state) {
            owned_ = std::move(base);
        }

        transaction(const transaction &) = delete;
        transaction &operator=(const transaction &) = delete;

        transaction(transaction &&from) noexcept
            : owner_(from.owner_), owned_(std::move(from.owned_)), epoch_(std::move(from.epoch_)),
              state_(std::move(from.state_)), resolution_(owner_->addresses_) {
            if (epoch_) {
                epoch_->root = &state_.root;
            }
        }

        transaction &operator=(transaction &&) = delete;

        ~transaction() {
            resolution_.clear();
            if (epoch_) {
                auto expected = Life::open;
                epoch_->life.compare_exchange_strong(expected, Life::abandoned,
                                                     std::memory_order_acq_rel);
            }
        }

        Self &owner() const noexcept {
            return *owner_;
        }

        typename Base::transaction &base() const {
            open();
            return *epoch_->base;
        }

        transaction_number number() const {
            open();
            return epoch_->number;
        }

        TableState state() const {
            open();
            return state_;
        }
    };

    class published {
        friend class TableStore;
        Self *owner_;
        typename Base::published base_;
        TableState state_;

        published(Self &owner, typename Base::published base, TableState state)
            : owner_(&owner), base_(std::move(base)), state_(state) {}

      public:
        using store_type = Self;

        Self &owner() const noexcept {
            return *owner_;
        }

        const typename Base::published &base() const noexcept {
            return base_;
        }

        transaction_number number() const noexcept {
            return base_.number();
        }

        TableState state() const noexcept {
            return state_;
        }
    };

    class lease_context {
        friend class TableStore;
        Self *owner_;
        std::shared_ptr<Epoch> epoch_;
        Access *access_;

        lease_context(Self &owner, std::shared_ptr<Epoch> epoch, Access *access)
            : owner_(&owner), epoch_(std::move(epoch)), access_(access) {}

      public:
        void validate() const {
            owner_->validate_lease(epoch_, access_);
        }

        template <class V> void validate_assignment(const V &value) const {
            validate();
            owner_->validate_value(epoch_, value);
        }

        template <class T> const Encoded *fixed_assignment(const fixed_ref<T> &value) const {
            return owner_->fixed_assignment(epoch_, value);
        }

        void assigned(const void *) const noexcept {}
    };

    explicit TableStore(Base &base) noexcept : base_(&base) {}

    TableStore(const TableStore &) = delete;
    TableStore &operator=(const TableStore &) = delete;

    Base &base_store_instance() const noexcept {
        return *base_;
    }

    published hold(typename Base::published base, TableState state = {}) {
        if (&base.owner() != base_) {
            throw store::InvalidTransaction(store::TransactionFault::wrong_store);
        }
        return {*this, std::move(base), state};
    }

    // Called after the owner publishes the base, with state captured before
    // publication. Invalidates every writer lease without owning publication.
    published complete(transaction &tx, typename Base::published base, TableState saved) {
        if (tx.owner_ != this || base.number() != tx.epoch_->number || &base.owner() != base_) {
            throw store::InvalidTransaction(store::TransactionFault::wrong_store);
        }
        tx.epoch_->life.store(Life::published, std::memory_order_release);
        tx.resolution_.clear();
        return hold(std::move(base), saved);
    }

    void discarded(transaction &tx) noexcept {
        tx.epoch_->life.store(Life::abandoned, std::memory_order_release);
        tx.resolution_.clear();
    }

    byte_count largest_object() const noexcept {
        const auto limit = base::NumberAccess::raw(base_->largest_object());
        constexpr auto overhead =
            sizeof(Header) + sizeof(typename Base::template stored_fixed_ref<std::byte>) + 4095;
        return byte_count::bytes(limit > overhead ? limit - overhead : 0);
    }

  private:
    template <class View>
    Access *containing(const void *field, std::size_t extent, const View &view) const noexcept {
        if constexpr (std::same_as<View, transaction>) {
            return addresses_.containing(field, extent, view.resolution_);
        } else {
            return addresses_.containing(field, extent);
        }
    }

    template <class View> void view_check(const View &view) const {
        if (&view.owner() != this) {
            throw store::InvalidReference(store::ReferenceFault::wrong_transaction);
        }
        static_cast<void>(view.number());
    }

    Access *record(transaction &tx, void *payload, std::size_t size) {
        auto value = std::make_unique<Access>();
        value->first = reinterpret_cast<std::uintptr_t>(payload);
        value->size = size;
        value->epoch = tx.epoch_;
        auto *result = value.get();
        access_.push_back(std::move(value));
        addresses_.insert(result->first, result);
        return result;
    }

    void validate_lease(const std::shared_ptr<Epoch> &epoch, const Access *access) const {
        if (epoch->life.load(std::memory_order_acquire) != Life::open) {
            throw store::InvalidReference(store::ReferenceFault::used_after_transaction);
        }
        try {
            static_cast<void>(epoch->base->number());
        } catch (const store::InvalidTransaction &) {
            throw store::InvalidReference(store::ReferenceFault::used_after_transaction);
        }
        if (!access->valid.load(std::memory_order_acquire) || access->epoch != epoch) {
            throw store::InvalidReference(store::ReferenceFault::holder_not_own);
        }
        // A live transaction may already be frozen for publication retry.
        // Keep provider write authority in force through the adapter instead
        // of trusting its number/life stamp alone. During initialization the
        // outer provider operation already holds that authority.
        if (!access->location.is_null()) {
            static_cast<void>(access->location.write_bytes(*epoch->base));
        }
    }

    struct Opened {
        Header metadata;
        std::span<const std::byte> bytes;
    };

    template <class View> Opened open_envelope(const Bytes &location, const View &view) const {
        view_check(view);
        const auto bytes = location.read_bytes(view.base());
        if (bytes.size() < sizeof(Header)) {
            throw base::Damaged(base::Damage::cut_short);
        }
        Header result;
        std::memcpy(&result, bytes.data(), sizeof(Header));
        const auto offset = result.offset.value();
        const auto size = result.size.value();
        if (offset < sizeof(Header) + sizeof(Encoded) || size == 0 || offset > bytes.size() ||
            size > bytes.size() - offset) {
            throw base::Damaged(base::Damage::invalid_value);
        }
        if constexpr (Check == store::Checking::checked) {
            if (result.type.value() == 0 || result.created.value() == 0) {
                throw base::Damaged(base::Damage::unknown_kind);
            }
            if (result.created.value() > base::NumberAccess::raw(view.number())) {
                throw store::InvalidReference(store::ReferenceFault::no_object);
            }
            const auto *payload = bytes.data() + offset;
            if (auto *access = containing(payload, static_cast<std::size_t>(size), view)) {
                if (!access->valid.load(std::memory_order_acquire) ||
                    access->epoch->life.load(std::memory_order_acquire) == Life::abandoned) {
                    throw store::InvalidReference(store::ReferenceFault::no_object);
                }
            }
        }
        return {result, bytes};
    }

    template <class View> Header header(const Bytes &location, const View &view) const {
        return open_envelope(location, view).metadata;
    }

    template <class T, class View> const T *payload(const Bytes &location, const View &view) const {
        return payload<T>(open_envelope(location, view));
    }

    template <class T> static const T *payload(const Opened &opened) {
        static_assert(base::StoreObject<T>);
        const auto h = opened.metadata;
        if constexpr (Check == store::Checking::checked) {
            if (h.type.value() != base::NumberAccess::raw(detail::type_of<T>())) {
                throw store::InvalidReference(store::ReferenceFault::other_type);
            }
        }
        if (h.size.value() != sizeof(T)) {
            throw store::InvalidReference(store::ReferenceFault::other_size);
        }
        const auto bytes = opened.bytes;
        using E = Envelope<T>;
        if (h.offset.value() != offsetof(E, object) || bytes.size() != sizeof(E)) {
            throw base::Damaged(base::Damage::invalid_value);
        }
        const auto *pointer = bytes.data() + h.offset.value();
        if (reinterpret_cast<std::uintptr_t>(pointer) % alignof(T) != 0 ||
            reinterpret_cast<std::uintptr_t>(bytes.data()) % alignof(E) != 0) {
            throw store::InvalidReference(store::ReferenceFault::other_alignment);
        }
        return std::launder(reinterpret_cast<const T *>(pointer));
    }

    template <class T, class F> auto make(transaction &tx, F &&initialise) {
        static_assert(base::StoreObject<T>);
        if constexpr (alignof(T) > 4096) {
            throw store::AllocationRefused(store::AllocationFault::alignment_too_large);
        }
        view_check(tx);
        if (byte_count::template of<T>() > largest_object()) {
            throw store::AllocationRefused(store::AllocationFault::too_large);
        }
        Access *access = nullptr;
        using E = Envelope<T>;
        using R = typename Base::template fixed_ref<E>;
        try {
            auto made = R::create(tx.base(), [&](E &envelope) {
                envelope.header.type = base::NumberAccess::raw(detail::type_of<T>());
                envelope.header.size = static_cast<std::uint64_t>(sizeof(T));
                envelope.header.created = base::NumberAccess::raw(tx.number());
                envelope.header.offset = static_cast<std::uint64_t>(offsetof(E, object));
                access = record(tx, &envelope.object, sizeof(T));
                std::invoke(initialise, envelope.object);
            });
            auto location = made.ref.template as<std::byte>();
            made.object.slot(&E::encoded_self).store(location);
            access->location = location;
            return std::tuple{std::move(made), access};
        } catch (...) {
            if (access != nullptr) {
                access->valid.store(false, std::memory_order_release);
            }
            throw;
        }
    }

    template <class T, class View> Bytes locate(ref<T> reference, const View &view) const {
        view_check(view);
        const auto location = Map::find(view.base(), view.state_.root, reference.id());
        if (!location || location->is_null()) {
            throw store::InvalidReference(store::ReferenceFault::no_object);
        }
        return *location;
    }

    template <class T>
    store::WriteLease<T, Self> lease(transaction &tx, const T *pointer, Access *access) {
        validate_lease(tx.epoch_, access);
        // Mutable access was admitted by the allocation provider at creation
        // or copy. This named provider boundary does not escape to structures.
        return store::LeaseAccess::object<T, Self>({*this, tx.epoch_, access},
                                                   const_cast<T *>(pointer));
    }

  public:
    template <class T, class View> const T &read(ref<T> reference, const View &view) const {
        return *payload<T>(locate(reference, view), view);
    }

    template <class T, class F>
    store::Created<ref<T>, T, Self> create(transaction &tx, F &&initialise) {
        static_assert(requires { T::store_type; }, "Copied objects require their store_type");
        static_assert(!T::store_type.is_none(), "Copied objects require a nonzero named type");
        qwm::Timer qwm_timer(qwm::c.tbl_ns);
        if (tx.state().next.is_null()) {
            throw store::AllocationRefused(store::AllocationFault::no_room);
        }
        auto [made, access] = make<T>(tx, std::forward<F>(initialise));
        try {
            // Initializers may themselves create children. Select the parent's
            // ID only after initialization, from the resulting current state.
            const auto id = tx.state_.next;
            if (id.is_null()) {
                throw store::AllocationRefused(store::AllocationFault::no_room);
            }
            const auto raw = base::NumberAccess::raw(id);
            const auto next = raw == std::numeric_limits<typename Id::representation>::max()
                                  ? Id::null()
                                  : id.next();
            typename Map::Batch batch(tx.base(), tx.state_.root);
            batch.set(id, access->location);
            auto writable = lease(tx, &made.ref.read(tx.base())->object, access);
            tx.state_.root = std::move(batch).commit();
            tx.state_.next = next;
            access->id = id;
            return {ref<T>::to(id), std::move(writable)};
        } catch (...) {
            access->valid.store(false, std::memory_order_release);
            throw;
        }
    }

    template <class T> store::WriteLease<T, Self> write(ref<T> reference, transaction &tx) {
        qwm::Timer qwm_timer(qwm::c.tbl_ns);
        auto location = locate(reference, tx);
        const auto *current = payload<T>(location, tx);
        auto *access = containing(current, sizeof(T), tx);
        if (header(location, tx).created.value() == base::NumberAccess::raw(tx.number())) {
            if (access == nullptr) {
                throw store::InvalidReference(store::ReferenceFault::holder_not_own);
            }
            return lease(tx, current, access);
        }
        using E = Envelope<T>;
        using R = typename Base::template fixed_ref<E>;
        // Bounds/type have been checked before forming an envelope pointer.
        const auto bytes = location.read_bytes(tx.base());
        if (bytes.size() != sizeof(E) ||
            header(location, tx).offset.value() != offsetof(E, object)) {
            throw base::Damaged(base::Damage::invalid_value);
        }
        const auto *source = std::launder(reinterpret_cast<const E *>(bytes.data()));
        auto copied = R::copy(tx.base(), *source);
        Access *fresh = nullptr;
        try {
            copied.object.with_object([&](E &object) {
                object.header.created = base::NumberAccess::raw(tx.number());
                fresh = record(tx, &object.object, sizeof(T));
            });
            fresh->id = reference.id();
            fresh->location = copied.ref.template as<std::byte>();
            copied.object.slot(&E::encoded_self).store(fresh->location);
            typename Map::Batch batch(tx.base(), tx.state_.root);
            batch.set(reference.id(), fresh->location);
            auto writable = lease(tx, &copied.ref.read(tx.base())->object, fresh);
            tx.state_.root = std::move(batch).commit();
            return writable;
        } catch (...) {
            if (fresh != nullptr) {
                fresh->valid.store(false, std::memory_order_release);
            }
            throw;
        }
    }

    template <class T> store::Removal remove(ref<T> reference, transaction &tx) {
        view_check(tx);
        const auto location = Map::find(tx.base(), tx.state_.root, reference.id());
        if (!location) {
            return store::Removal::absent;
        }
        const auto h = header(*location, tx);
        const auto bytes = location->read_bytes(tx.base());
        auto *access = containing(bytes.data() + h.offset.value(), 0, tx);
        const auto result = Map::remove(tx.base(), tx.state_.root, reference.id());
        tx.state_.root = result.root;
        tx.resolution_.clear();
        // Published access metadata remains valid for its old views. Only an
        // outstanding writer lease to this transaction's own copy is revoked.
        if (access != nullptr) {
            if (access->epoch == tx.epoch_) {
                access->valid.store(false, std::memory_order_release);
            }
        }
        return store::Removal::removed;
    }

    template <class T, class F>
    store::Created<fixed_ref<T>, T, Self> create_fixed(transaction &tx, F &&initialise) {
        auto [made, access] = make<T>(tx, std::forward<F>(initialise));
        fixed_ref<T> reference;
        reference.location_ = access->location;
        reference.origin_ = tx.epoch_;
        return {std::move(reference), lease(tx, &made.ref.read(tx.base())->object, access)};
    }

    template <class T> auto copy_fixed(transaction &tx, const T &source) {
        return create_fixed<T>(tx, [&](T &destination) {
            store::ObjectLayout<T, Self>::clone(store::LayoutAccess::memory<T>(&destination),
                                                source);
        });
    }

    template <class T, class View>
    const T *read_fixed(fixed_ref<T> reference, const View &view) const {
        view_check(view);
        if (reference.is_null()) {
            return nullptr;
        }
        check_origin(reference);
        return payload<T>(reference.location_, view);
    }

    template <class T> auto write_fixed(fixed_ref<T> reference, transaction &tx) {
        if (reference.is_null()) {
            throw store::InvalidReference(store::ReferenceFault::null_reference);
        }
        check_origin(reference);
        const auto *pointer = payload<T>(reference.location_, tx);
        if (header(reference.location_, tx).created.value() !=
            base::NumberAccess::raw(tx.number())) {
            throw store::InvalidReference(store::ReferenceFault::holder_not_own);
        }
        auto *access = containing(pointer, sizeof(T), tx);
        if (access == nullptr) {
            throw store::InvalidReference(store::ReferenceFault::holder_not_own);
        }
        return lease(tx, pointer, access);
    }

    store::AllocatedBytes<Self> allocate(transaction &tx, byte_count size, alignment align) {
        view_check(tx);
        const auto count = base::NumberAccess::raw(size);
        const auto alignment_value = base::NumberAccess::raw(align);
        if (size > largest_object()) {
            throw store::AllocationRefused(store::AllocationFault::too_large);
        }
        if (count == 0) {
            throw store::AllocationRefused(store::AllocationFault::zero_size);
        }
        if (alignment_value > 4096) {
            throw store::AllocationRefused(store::AllocationFault::alignment_too_large);
        }

        struct Prefix {
            Header header;
            Encoded self;
        };

        const auto offset = (sizeof(Prefix) + alignment_value - 1) & ~(alignment_value - 1);
        if (count > std::numeric_limits<std::uint64_t>::max() - offset) {
            throw store::AllocationRefused(store::AllocationFault::too_large);
        }
        const auto storage_alignment =
            alignment_value < alignof(Prefix) ? alignment::template of<Prefix>() : align;
        auto made =
            Bytes::allocate(tx.base(), byte_count::bytes(count + offset), storage_alignment);
        Access *access = nullptr;
        fixed_ref<std::byte> reference;
        try {
            made.object.with_bytes([&](auto bytes) {
                auto *prefix = std::construct_at(reinterpret_cast<Prefix *>(bytes.data()));
                prefix->header.type = base::NumberAccess::raw(store::ObjectType::named("bytes"));
                prefix->header.size = count;
                prefix->header.created = base::NumberAccess::raw(tx.number());
                prefix->header.offset = offset;
                prefix->self.store(tx.base(), made.ref);
                reference.location_ = made.ref;
                reference.origin_ = tx.epoch_;
                access = record(tx, bytes.data() + offset, static_cast<std::size_t>(count));
                access->location = made.ref;
            });
            return {reference,
                    store::LeaseAccess::bytes<Self>({*this, tx.epoch_, access},
                                                    {reinterpret_cast<std::byte *>(access->first),
                                                     static_cast<std::size_t>(count)}),
                    size};
        } catch (...) {
            if (access != nullptr) {
                access->valid.store(false, std::memory_order_release);
            }
            throw;
        }
    }

    template <class View>
    std::span<const std::byte> read_bytes(fixed_ref<std::byte> reference, const View &view) const {
        view_check(view);
        if (reference.is_null()) {
            return {};
        }
        check_origin(reference);
        const auto opened = open_envelope(reference.location_, view);
        const auto h = opened.metadata;
        const auto bytes = opened.bytes;
        return bytes.subspan(static_cast<std::size_t>(h.offset.value()),
                             static_cast<std::size_t>(h.size.value()));
    }

  private:
    template <class, class, bool> friend class StoredRef;

    template <class View>
    static const Encoded &encoded_self(const Bytes &location, const Opened &opened,
                                       const View &view) {
        const auto *address = opened.bytes.data() + sizeof(Header);
        if (reinterpret_cast<std::uintptr_t>(address) % alignof(Encoded) != 0) {
            throw base::Damaged(base::Damage::invalid_value);
        }
        const auto &encoded = *std::launder(reinterpret_cast<const Encoded *>(address));
        if constexpr (Check == store::Checking::checked) {
            if (encoded.load(view.base()) != location) {
                throw base::Damaged(base::Damage::inconsistent);
            }
        }
        return encoded;
    }

    template <class T, class View> fixed_ref<T> bind_fixed(Bytes location, const View &view) const {
        fixed_ref<T> result;
        result.location_ = std::move(location);
        if (!result.is_null()) {
            const auto opened = open_envelope(result.location_, view);
            static_cast<void>(encoded_self(result.location_, opened, view));
            if (auto *access = containing(
                    opened.bytes.data() + opened.metadata.offset.value(), 0, view)) {
                result.origin_ = access->epoch;
            }
        }
        return result;
    }

  public:
    auto write_bytes(fixed_ref<std::byte> reference, transaction &tx) {
        if (reference.is_null()) {
            throw store::InvalidReference(store::ReferenceFault::null_reference);
        }
        const auto bytes = read_bytes(reference, tx);
        const auto h = header(reference.location_, tx);
        auto *access = containing(bytes.data(), bytes.size(), tx);
        if (h.created.value() != base::NumberAccess::raw(tx.number()) || access == nullptr) {
            throw store::InvalidReference(store::ReferenceFault::holder_not_own);
        }
        validate_lease(tx.epoch_, access);
        return store::LeaseAccess::bytes<Self>(
            {*this, tx.epoch_, access}, {const_cast<std::byte *>(bytes.data()), bytes.size()});
    }

    template <class View>
    void validate_holder(const View &view, const void *field, byte_count extent,
                         bool writing) const {
        view_check(view);
        if constexpr (Check == store::Checking::checked) {
            auto *access = containing(
                field, static_cast<std::size_t>(base::NumberAccess::raw(extent)), view);
            if (access == nullptr) {
                // A fresh adapter may read an already-published owner's state.
                // No arbitrary first-read cache is built. The caller must have
                // obtained this field through a valid read; provider admission
                // and holder diagnostics, when supplied, remain in force.
                if (!writing) {
                    if constexpr (requires {
                                      view.base().owner().validate_holder(view.base(), field,
                                                                          extent, false);
                                  }) {
                        view.base().owner().validate_holder(view.base(), field, extent, false);
                    }
                    return;
                }
                throw store::InvalidReference(store::ReferenceFault::holder_not_own);
            }
            if (writing) {
                if constexpr (std::same_as<View, transaction>) {
                    validate_lease(view.epoch_, access);
                } else {
                    throw store::InvalidReference(store::ReferenceFault::holder_not_own);
                }
            } else {
                if (!access->valid.load(std::memory_order_acquire) ||
                    access->epoch->life.load(std::memory_order_acquire) == Life::abandoned ||
                    access->epoch->number > view.number()) {
                    throw store::InvalidReference(store::ReferenceFault::no_object);
                }
                if (!access->id.is_null()) {
                    const auto at = Map::find(view.base(), view.state_.root, access->id);
                    if (!at || *at != access->location) {
                        throw store::InvalidReference(store::ReferenceFault::no_object);
                    }
                }
            }
        }
    }

  private:
    template <class T> void check_origin(const fixed_ref<T> &reference) const {
        if constexpr (Check == store::Checking::checked) {
            if (reference.origin_ &&
                reference.origin_->life.load(std::memory_order_acquire) == Life::abandoned) {
                throw store::InvalidReference(store::ReferenceFault::used_after_transaction);
            }
        }
    }

    struct AssignmentView {
        const Self *table;
        const Epoch *epoch;

        const Self &owner() const noexcept {
            return *table;
        }

        const typename Base::transaction &base() const noexcept {
            return *epoch->base;
        }

        transaction_number number() const {
            return epoch->base->number();
        }
    };

    template <class V> void validate_value(const std::shared_ptr<Epoch> &, const V &) const {
        static_assert(base::PlainValue<V>);
    }

    template <class T>
    void validate_value(const std::shared_ptr<Epoch> &epoch, const ref<T> &value) const {
        if (!value.is_null()) {
            const auto location = Map::find(*epoch->base, *epoch->root, value.id());
            if (!location) {
                throw store::InvalidReference(store::ReferenceFault::no_object);
            }
            if constexpr (Check == store::Checking::checked) {
                static_cast<void>(payload<T>(*location, AssignmentView{this, epoch.get()}));
            }
        }
    }

    template <class T>
    void validate_value(const std::shared_ptr<Epoch> &epoch, const fixed_ref<T> &value) const {
        static_cast<void>(fixed_assignment(epoch, value));
    }

    template <class T>
    const Encoded *fixed_assignment(const std::shared_ptr<Epoch> &epoch,
                                    const fixed_ref<T> &value) const {
        if (value.is_null()) {
            return nullptr;
        }
        check_origin(value);
        const auto view = AssignmentView{this, epoch.get()};
        const auto opened = open_envelope(value.location_, view);
        if constexpr (!std::same_as<T, std::byte>) {
            static_cast<void>(payload<T>(opened));
        }
        return &encoded_self(value.location_, opened, view);
    }

    template <class T>
    const Encoded *fixed_assignment(transaction &tx, const fixed_ref<T> &value) const {
        view_check(tx);
        return fixed_assignment(tx.epoch_, value);
    }

  public:
    template <class V> void validate_target(transaction &tx, const V &value) const {
        view_check(tx);
        validate_value(tx.epoch_, value);
    }
};
} // namespace gyldan::object_table
