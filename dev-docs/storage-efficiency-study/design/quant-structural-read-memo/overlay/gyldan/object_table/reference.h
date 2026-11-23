#pragma once
#include <gyldan/object_table/identity.h>
#include <gyldan/store/reference.h>

namespace gyldan::object_table {
template <class T, class S> class CopiedRef {
    typename S::object_id id_ = S::object_id::null();
    template <class, class> friend class CopiedRef;

  public:
    using object = T;
    using store_type = S;
    CopiedRef() noexcept = default;

    static CopiedRef null() noexcept {
        return {};
    }

    static CopiedRef to(typename S::object_id id) noexcept {
        CopiedRef result;
        result.id_ = id;
        return result;
    }

    bool is_null() const noexcept {
        return id_.is_null();
    }

    typename S::object_id id() const {
        if (is_null()) {
            throw store::InvalidReference(store::ReferenceFault::null_reference);
        }
        return id_;
    }

    template <class U> CopiedRef<U, S> as() const noexcept {
        return CopiedRef<U, S>::to(id_);
    }

    friend bool operator==(const CopiedRef &, const CopiedRef &) noexcept = default;

    template <class View> const T &read(const View &view) const {
        return view.owner().template read<T>(*this, view);
    }

    auto write(typename S::transaction &tx) const {
        return tx.owner().template write<T>(*this, tx);
    }

    template <class F> static auto create(typename S::transaction &tx, F &&initialise) {
        return tx.owner().template create<T>(tx, std::forward<F>(initialise));
    }

    store::Removal remove(typename S::transaction &tx) const {
        return tx.owner().remove(*this, tx);
    }
};

template <class T, class S> class FixedRef {
    typename S::base_store::template fixed_ref<std::byte> location_{};
    typename S::fixed_origin origin_;
    template <class, class> friend class FixedRef;
    template <class, class, bool> friend class StoredRef;
    friend S;

  public:
    using object = T;
    using store_type = S;
    FixedRef() noexcept = default;

    static FixedRef null() noexcept {
        return {};
    }

    bool is_null() const noexcept {
        return location_.is_null();
    }

    friend bool operator==(const FixedRef &a, const FixedRef &b) noexcept {
        return a.location_ == b.location_;
    }

    // [SRM] memo keys: location identity only (no origin refcount traffic).
    std::size_t srm_hash() const noexcept {
        return std::hash<decltype(location_.location())>{}(location_.location());
    }

    template <class U> bool srm_same(const FixedRef<U, S> &other) const noexcept {
        return location_.location() == other.location_.location();
    }

    auto srm_location() const noexcept {
        return location_.location().template as<std::byte>();
    }

    template <class U> FixedRef<U, S> as() const noexcept {
        FixedRef<U, S> result;
        result.location_ = location_;
        result.origin_ = origin_;
        return result;
    }

    template <class View> const T *read(const View &view) const {
        return view.owner().template read_fixed<T>(*this, view);
    }

    auto write(typename S::transaction &tx) const {
        return tx.owner().template write_fixed<T>(*this, tx);
    }

    template <class F> static auto create(typename S::transaction &tx, F &&initialise) {
        return tx.owner().template create_fixed<T>(tx, std::forward<F>(initialise));
    }

    static auto create(typename S::transaction &tx) {
        return create(tx, [](T &) {});
    }

    static auto copy(typename S::transaction &tx, const T &source) {
        return tx.owner().template copy_fixed<T>(tx, source);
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

template <class T, class S, bool Copied> class StoredRef {
    using Runtime = std::conditional_t<Copied, CopiedRef<T, S>, FixedRef<T, S>>;
    using Field = std::conditional_t<Copied, base::Fixed<base::WireU64>,
                                     typename S::base_store::template stored_fixed_ref<std::byte>>;
    Field field_{};
    friend struct store::LayoutAccess;
    template <class, class> friend class store::PreparedWrite;
    template <class, class> friend class store::FieldSlot;

    void clone_word(const StoredRef &source) noexcept {
        store::LayoutAccess::clone_field(field_, source.field_);
    }

    void install(const Runtime &value) noexcept
        requires Copied
    {
        field_ = value.is_null() ? std::uint64_t{0} : base::NumberAccess::raw(value.id());
    }

    void install(const Field *source) noexcept
        requires(!Copied)
    {
        if (source == nullptr) {
            Field null{};
            store::LayoutAccess::clone_field(field_, null);
        } else {
            store::LayoutAccess::clone_field(field_, *source);
        }
    }

    void capture_assignment(const typename S::lease_context &context, const Runtime &value)
        requires(!Copied)
    {
        install(context.fixed_assignment(value));
    }

  public:
    using value_type = Runtime;
    StoredRef() noexcept = default;
    StoredRef(const StoredRef &) = delete;
    StoredRef &operator=(const StoredRef &) = delete;

    template <class View> Runtime load(const View &view) const {
        view.owner().validate_holder(view, this, base::ByteCount::of<StoredRef>(), false);
        if constexpr (Copied) {
            using Id = typename S::object_id;
            const auto raw = field_.value();
            if (raw > std::numeric_limits<typename Id::representation>::max()) {
                throw base::Damaged(base::Damage::invalid_value);
            }
            return Runtime::to(
                base::NumberAccess::make<Id>(static_cast<typename Id::representation>(raw)));
        } else {
            return view.owner().template bind_fixed<T>(field_.load(view.base()), view);
        }
    }

    void store(typename S::transaction &tx, Runtime value) {
        tx.owner().validate_holder(tx, this, base::ByteCount::of<StoredRef>(), true);
        if constexpr (Copied) {
            tx.owner().validate_target(tx, value);
            install(value);
        } else {
            install(tx.owner().fixed_assignment(tx, value));
        }
    }

    void clear(typename S::transaction &tx) {
        store(tx, Runtime::null());
    }

    store::Removal remove(typename S::transaction &tx)
        requires Copied
    {
        tx.owner().validate_holder(tx, this, base::ByteCount::of<StoredRef>(), true);
        const auto result = load(tx).remove(tx);
        install(Runtime::null());
        return result;
    }

    template <class View> decltype(auto) read(const View &view) const {
        return load(view).read(view);
    }

    auto write(typename S::transaction &tx) const {
        return load(tx).write(tx);
    }
};
} // namespace gyldan::object_table

namespace gyldan::store {
template <class T, class S>
struct RuntimeReferenceFamily<object_table::CopiedRef<T, S>> : std::true_type {};

template <class T, class S>
struct RuntimeReferenceFamily<object_table::FixedRef<T, S>> : std::true_type {};

template <class T, class S, bool C> struct FieldValue<object_table::StoredRef<T, S, C>> {
    using type = std::conditional_t<C, object_table::CopiedRef<T, S>, object_table::FixedRef<T, S>>;
};

template <class T, class Owner, class S>
    requires std::same_as<object_table::CopiedRef<T, Owner>, typename S::template ref<T>>
struct ValueBinding<object_table::CopiedRef<T, Owner>, S> {
    using held = typename S::template stored_ref<T>;
    using read = object_table::CopiedRef<T, Owner>;

    template <class View> static read read_value(const View &view, const held &value) {
        return value.load(view);
    }
};

template <class T, class Owner, class S>
    requires std::same_as<object_table::FixedRef<T, Owner>, typename S::template fixed_ref<T>>
struct ValueBinding<object_table::FixedRef<T, Owner>, S> {
    using held = typename S::template stored_fixed_ref<T>;
    using read = object_table::FixedRef<T, Owner>;

    template <class View> static read read_value(const View &view, const held &value) {
        return value.load(view);
    }
};

// A prepared fixed assignment owns the encoding copied from the current
// provider view. Installation only copies it to the destination field.
template <class T, class S> class PreparedWrite<S, object_table::StoredRef<T, S, false>> {
    using Field = object_table::StoredRef<T, S, false>;
    using Value = typename Field::value_type;
    friend class FieldSlot<S, Field>;
    typename S::lease_context context_;
    Field *field_;
    Field encoded_{};

    PreparedWrite(typename S::lease_context context, Field *field, const Value &value)
        : context_(std::move(context)), field_(field) {
        encoded_.capture_assignment(context_, value);
    }

  public:
    PreparedWrite(const PreparedWrite &) = delete;
    PreparedWrite &operator=(const PreparedWrite &) = delete;

    PreparedWrite(PreparedWrite &&source) noexcept
        : context_(std::move(source.context_)), field_(std::exchange(source.field_, nullptr)) {
        encoded_.clone_word(source.encoded_);
    }

    PreparedWrite &operator=(PreparedWrite &&) = delete;

    void install() && noexcept {
        if (field_ == nullptr) {
            std::terminate();
        }
        field_->clone_word(encoded_);
        context_.assigned(field_);
        field_ = nullptr;
    }
};
} // namespace gyldan::store

namespace gyldan::base {
template <class T, class S>
struct holds_no_address<object_table::CopiedRef<T, S>> : std::false_type {};

template <class T, class S>
struct holds_no_address<object_table::FixedRef<T, S>> : std::false_type {};
} // namespace gyldan::base
