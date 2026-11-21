#pragma once

#include <cstring>
#include <functional>
#include <limits>
#include <memory>
#include <optional>
#include <span>
#include <utility>
#include <gyldan/base/number.h>
#include <gyldan/bplus_tree/bplus_tree.h>
#include <gyldan/bplus_tree/intern_pool.h>
#include <gyldan/bplus_tree/radix_binding.h>
#include <gyldan/bplus_tree/reference_keys.h>
#include <gyldan/generations/generations.h>
#include <gyldan/grow_list/grow_history.h>
#include <gyldan/object_table/table_store.h>
#include <gyldan/engine/errors.h>
#include <gyldan/srm_count.h>

namespace gyldan::engine {

// Intern IDs are private, unit-local coordinates. The caller must retain the
// owning unit; equal ordinals from two units do not identify the same bytes.
class InternId : public base::TypedNumber<InternId, std::uint64_t> {
    friend struct base::NumberAccess;

    explicit constexpr InternId(std::uint64_t value) noexcept : TypedNumber(value) {}

    static constexpr InternId from_representation(std::uint64_t value) {
        if (value == 0) {
            throw base::Damaged(base::Damage::invalid_value);
        }
        return InternId(value);
    }
};

struct InternIdCodec {
    static constexpr InternId from_external(std::uint64_t value) {
        return base::NumberAccess::make<InternId>(value);
    }

    static constexpr std::uint64_t to_external(InternId value) noexcept {
        return base::NumberAccess::raw(value);
    }
};

class RecordNumber : public base::TypedNumber<RecordNumber, std::uint64_t> {
    friend struct base::NumberAccess;

    explicit constexpr RecordNumber(std::uint64_t value) noexcept : TypedNumber(value) {}

    static constexpr RecordNumber from_representation(std::uint64_t value) noexcept {
        return RecordNumber(value);
    }
};

struct RecordNumberCodec {
    static constexpr RecordNumber from_external(std::uint64_t value) noexcept {
        return base::NumberAccess::make<RecordNumber>(value);
    }

    static constexpr std::uint64_t to_external(RecordNumber value) noexcept {
        return base::NumberAccess::raw(value);
    }
};

namespace storage_detail {
inline base::ByteCount value_payload_limit(base::ByteCount allocation_limit) noexcept {
    const auto available = base::NumberAccess::raw(allocation_limit);
    constexpr auto framing = sizeof(base::Fixed<base::WireU64>);
    return base::ByteCount::bytes(available >= framing ? available - framing : 0);
}

inline base::ByteCount value_allocation_size(base::ByteCount requested,
                                             base::ByteCount allocation_limit) {
    const auto limit = value_payload_limit(allocation_limit);
    constexpr auto framing = sizeof(base::Fixed<base::WireU64>);
    if (base::NumberAccess::raw(allocation_limit) < framing || requested > limit) {
        throw ValueTooLarge(requested, limit);
    }
    // Subtraction above proves this sum cannot overflow before the allocator
    // or a segment is touched.
    return base::ByteCount::bytes(base::NumberAccess::raw(requested) + framing);
}

template <class S> struct Model {
    using Blob = typename S::template fixed_ref<std::byte>;
    using Binding = bplus_tree::RadixBinding<S>;
    using Index = bplus_tree::BPlusTree<Binding, bplus_tree::DirectByteKeys<Binding>, Blob>;
    using History = grow_list::GrowHistory<S, RecordNumber, Blob>;
    using Pool = bplus_tree::InternPool<Binding>;
    using InternForward =
        bplus_tree::BPlusTree<Binding, bplus_tree::AdoptedByteKeys<Binding>, InternId>;
    using InternReverse = bplus_tree::BPlusTree<Binding, bplus_tree::FixedKeys<Binding, InternId>,
                                                typename Binding::Ref>;
};

template <class S> struct Root {
    static constexpr auto store_type = store::ObjectType::named("engstate");
    typename Model<S>::Binding::StoredState directory;
    typename Model<S>::Index::StoredRoot index;
    typename grow_list::RadixSlots<S>::StoredRef history_domain;
    typename Model<S>::History::StoredRef history;
    typename Model<S>::Pool::Tree::StoredRoot pool;
    typename Model<S>::InternForward::StoredRoot interns;
    typename Model<S>::InternReverse::StoredRoot intern_values;
    base::Fixed<base::WireU64> next_intern{std::uint64_t{1}};
};

template <class S> struct Anchor {
    static constexpr auto store_type = store::ObjectType::named("enganchr");
    typename S::StoredTableState table;
    base::Fixed<base::WireU64> model{};
    typename S::base_store::template stored_fixed_ref<Anchor> previous;
    base::Fixed<base::WireU64> generation{};
};
} // namespace storage_detail
} // namespace gyldan::engine

namespace gyldan::store {
template <class S>
struct ObjectLayout<engine::storage_detail::Root<S>, S>
    : MemberLayout<
          engine::storage_detail::Root<S>, S, &engine::storage_detail::Root<S>::directory,
          &engine::storage_detail::Root<S>::index, &engine::storage_detail::Root<S>::history_domain,
          &engine::storage_detail::Root<S>::history, &engine::storage_detail::Root<S>::pool,
          &engine::storage_detail::Root<S>::interns,
          &engine::storage_detail::Root<S>::intern_values,
          &engine::storage_detail::Root<S>::next_intern> {};
} // namespace gyldan::store

namespace gyldan::engine {

// Owns one allocation/object-ID/publication domain. Model values and logical
// records are opaque bytes here; Core semantics remain in the model layer.
// Base must provide named Generations roots and publication. Memory supplies
// the heap provider; a future Shared assembly supplies its native provider.
template <class Base> class UnitStorage {
  public:
    using Store = object_table::TableStore<Base>;
    using Bytes = std::span<const std::byte>;
    using KeyView = bplus_tree::KeyView;
    using InternId = engine::InternId;

    struct Row {
        KeyView key;
        Bytes value;
    };

    struct Record {
        RecordNumber number;
        Bytes value;
    };

  private:
    using Model = storage_detail::Model<Store>;
    using Root = storage_detail::Root<Store>;
    using RootRef = typename Store::template ref<Root>;
    using Blob = typename Model::Blob;
    using Binding = typename Model::Binding;
    using Index = typename Model::Index;
    using History = typename Model::History;
    using Pool = typename Model::Pool;
    using InternForward = typename Model::InternForward;
    using InternReverse = typename Model::InternReverse;
    using Anchor = storage_detail::Anchor<Store>;
    using AnchorRef = typename Base::template fixed_ref<Anchor>;
    using Word = base::Fixed<base::WireU64>;
    inline static constexpr auto root_slot = generations::RootSlot::at(0);
    inline static constexpr auto index_id = bplus_tree::TreeId::of(1);
    inline static constexpr auto pool_id = bplus_tree::TreeId::of(2);
    inline static constexpr auto intern_forward_id = bplus_tree::TreeId::of(3);
    inline static constexpr auto intern_reverse_id = bplus_tree::TreeId::of(4);

    struct Context {
        std::shared_ptr<Base> base;
        Store table;
        std::shared_ptr<typename Binding::Identity> identity =
            std::make_shared<typename Binding::Identity>();

        explicit Context(std::shared_ptr<Base> provider)
            : base(std::move(provider)), table(*base) {}
    };

    std::shared_ptr<Context> context_;

    static auto anchor(const Context &context, const typename Base::published &view) {
        return context.base->root(view, root_slot).template as<Anchor>();
    }

    static auto table_state(const Context &context, const typename Base::published &view) {
        const auto root = anchor(context, view);
        return root.is_null() ? typename Store::TableState{} : root.read(view)->table.load(view);
    }

    static RootRef model_root(const Context &context, const typename Base::published &view) {
        const auto root = anchor(context, view);
        if (root.is_null()) {
            return RootRef::null();
        }
        const auto id = root.read(view)->model.value();
        if (id == 0) {
            throw base::Damaged(base::Damage::invalid_value);
        }
        return RootRef::to(base::NumberAccess::make<typename Store::object_id>(id));
    }

    template <class Read> static Bytes bytes(const Read &view, Blob blob) {
        const auto payload = blob.read_bytes(view);
        if (payload.size() < sizeof(Word)) {
            throw base::Damaged(base::Damage::cut_short);
        }
        Word size;
        std::memcpy(&size, payload.data(), sizeof(size));
        if (size.value() != payload.size() - sizeof(Word)) {
            throw base::Damaged(base::Damage::invalid_value);
        }
        return payload.subspan(sizeof(Word));
    }

    static Blob capture(typename Store::transaction &tx, Bytes value) {
        const auto size = storage_detail::value_allocation_size(
            base::ByteCount::bytes(static_cast<std::uint64_t>(value.size())),
            tx.owner().largest_object());
        auto made = Blob::allocate(tx, size, base::Alignment::word());
        made.object.with_bytes([&](auto memory) {
            const Word size(static_cast<std::uint64_t>(value.size()));
            std::memcpy(memory.data(), &size, sizeof(size));
            if (!value.empty()) {
                std::memcpy(memory.data() + sizeof(Word), value.data(), value.size());
            }
        });
        return made.ref;
    }

    static bool starts_with(KeyView value, KeyView prefix) noexcept {
        return value.size() >= prefix.size() &&
               (prefix.empty() || std::memcmp(value.data(), prefix.data(), prefix.size()) == 0);
    }

    static RootRef initialise(typename Store::transaction &tx) {
        const auto root = RootRef::create(tx, [](Root &) {}).ref;
        const auto domain = grow_list::RadixSlots<Store>::create(tx);
        const auto history = History::create(tx, domain);
        root.write(tx).with_object([&](Root &value) {
            value.history_domain.store(tx, domain);
            value.history.store(tx, history);
        });
        return root;
    }

  public:
    class View {
        friend class UnitStorage;
        std::shared_ptr<Context> context_;
        typename Store::published view_;
        RootRef root_;
        AnchorRef anchor_;

        View(std::shared_ptr<Context> context, typename Store::published view, RootRef root,
             AnchorRef anchor)
            : context_(std::move(context)), view_(std::move(view)), root_(root), anchor_(anchor) {}

      public:
        // [SRM] per-View memo, shared by copies of this View (ModelView layers and
        // checkpoint points copy Views). Borrowed pointers never outlive view_.
        struct Memo {
            const Root *root = nullptr;
            std::optional<typename Binding::State> state;
            std::optional<typename Index::Root> index;
            std::optional<typename InternForward::Root> interns;
            std::optional<typename InternReverse::Root> intern_values;
            typename Binding::Memo binding;
        };

      private:
        mutable std::shared_ptr<Memo> memo_;

        Memo &memo() const {
            if (!memo_) {
                memo_ = std::make_shared<Memo>();
            }
            return *memo_;
        }

        const Root &decoded_root() const {
#if SRM_ROOT
            auto &m = memo();
            if (m.root == nullptr) {
                SRM_INC(root_decode);
                m.root = &root_.read(view_);
            } else {
                SRM_INC(root_hit);
            }
            return *m.root;
#else
            SRM_INC(root_decode);
            return root_.read(view_);
#endif
        }

        typename Binding::State directory_state(const Root &root) const {
#if SRM_ROOT
            auto &m = memo();
            if (!m.state) {
                m.state.emplace(root.directory.load(view_, context_->identity));
            }
            return *m.state;
#else
            return root.directory.load(view_, context_->identity);
#endif
        }

        typename Binding::Memo *binding_memo() const {
#if SRM_LEAF || SRM_NODE
            return &memo().binding;
#else
            return nullptr;
#endif
        }

        template <class Tree, class Stored, class Read>
        typename Tree::Root tree_root(std::optional<typename Tree::Root> Memo::*slot,
                                      const Stored &stored, const Read &read) const {
#if SRM_ROOT
            auto &m = memo();
            if (!(m.*slot)) {
                (m.*slot).emplace(stored.load(read));
            }
            return *(m.*slot);
#else
            static_cast<void>(slot);
            return stored.load(read);
#endif
        }

      public:
        bool empty() const noexcept {
            return root_.is_null();
        }

        auto generation() const {
            if (anchor_.is_null()) {
                return view_.number();
            }
            const auto number = anchor_.read(view_.base())->generation.value();
            if (number == 0 || number > base::NumberAccess::raw(view_.number())) {
                throw base::Damaged(base::Damage::invalid_value);
            }
            return base::NumberAccess::make<typename Base::transaction_number>(number);
        }

        std::optional<View> previous() const {
            if (anchor_.is_null()) {
                return std::nullopt;
            }
            const auto *current = anchor_.read(view_.base());
            if (current->generation.value() == 0) {
                throw base::Damaged(base::Damage::invalid_value);
            }
            const auto previous = current->previous.load(view_.base());
            if (previous.is_null()) {
                return std::nullopt;
            }
            const auto *before = previous.read(view_.base());
            if (before->generation.value() == 0 ||
                before->generation.value() >= current->generation.value() ||
                before->model.value() == 0) {
                throw base::Damaged(base::Damage::invalid_value);
            }
            const auto saved = before->table.load(view_.base());
            const auto root = RootRef::to(
                base::NumberAccess::make<typename Store::object_id>(before->model.value()));
            return View(context_, context_->table.hold(view_.base(), saved), root, previous);
        }

        std::optional<InternId> find_intern(KeyView key) const {
            if (empty()) {
                return std::nullopt;
            }
            const auto &root = decoded_root();
            const auto state = directory_state(root);
            typename Binding::template Reader<typename Store::published> read(
                view_, state, intern_forward_id, binding_memo());
            return InternForward::find(
                read, tree_root<InternForward>(&Memo::interns, root.interns, read), key);
        }

        KeyView interned(InternId id) const {
            if (empty()) {
                throw store::InvalidReference(store::ReferenceFault::no_object);
            }
            const auto &root = decoded_root();
            const auto state = directory_state(root);
            typename Binding::template Reader<typename Store::published> read(
                view_, state, intern_reverse_id, binding_memo());
            const auto found = InternReverse::find(
                read, tree_root<InternReverse>(&Memo::intern_values, root.intern_values, read), id);
            if (!found) {
                throw store::InvalidReference(store::ReferenceFault::no_object);
            }
            return bplus_tree::DirectByteKeys<Binding>::view(read, *found);
        }

        std::optional<Bytes> get(KeyView key) const {
            if (empty()) {
                return std::nullopt;
            }
            const auto &root = decoded_root();
            const auto state = directory_state(root);
            typename Binding::template Reader<typename Store::published> read(
                view_, state, index_id, binding_memo());
            const auto found =
                Index::find(read, tree_root<Index>(&Memo::index, root.index, read), key);
            return found ? std::optional(bytes(view_, *found)) : std::nullopt;
        }

        std::optional<Row> first_at_or_after(KeyView key) const {
            if (empty()) {
                return std::nullopt;
            }
            const auto &root = decoded_root();
            const auto state = directory_state(root);
            typename Binding::template Reader<typename Store::published> read(
                view_, state, index_id, binding_memo());
            const auto tree = tree_root<Index>(&Memo::index, root.index, read);
            auto cursor = Index::lower_bound(read, tree, key);
            if (cursor.at_end()) {
                return std::nullopt;
            }
            return Row{cursor.key(), bytes(view_, cursor.value())};
        }

        template <class Visit> void for_prefix(KeyView prefix, Visit &&visit) const {
            if (empty()) {
                return;
            }
            const auto &root = decoded_root();
            const auto state = directory_state(root);
            typename Binding::template Reader<typename Store::published> read(
                view_, state, index_id, binding_memo());
            const auto tree = tree_root<Index>(&Memo::index, root.index, read);
            auto cursor = Index::lower_bound(read, tree, prefix);
            while (!cursor.at_end() && starts_with(cursor.key(), prefix)) {
                std::invoke(visit, cursor.key(), bytes(view_, cursor.value()));
                cursor.next();
            }
        }

        std::optional<Record> history_at_or_before(RecordNumber cutoff) const {
            if (empty()) {
                return std::nullopt;
            }
            const auto &root = root_.read(view_);
            const auto found = History::view(view_, root.history.load(view_)).at_or_before(cutoff);
            return found ? std::optional(Record{found->key(), bytes(view_, found->value())})
                         : std::nullopt;
        }
    };

    class Writer {
        friend class UnitStorage;
        std::shared_ptr<Context> context_;
        typename Store::transaction tx_;
        RootRef root_;
        store::WriteLease<Root, Store> lease_;
        typename Binding::State state_;
        typename Binding::Writer writer_;
        typename Index::Root index_;
        typename History::Ref history_;
        typename Pool::Root pool_;
        typename InternForward::Root interns_;
        typename InternReverse::Root intern_values_;
        std::uint64_t next_intern_;
        bool closed_ = false;

        void open() const {
            if (closed_) {
                throw store::InvalidTransaction(store::TransactionFault::not_open);
            }
            static_cast<void>(tx_.number());
        }

        Writer(std::shared_ptr<Context> context,
               std::unique_ptr<typename Base::transaction> base_tx,
               typename Store::TableState state, RootRef root)
            : context_(std::move(context)), tx_(context_->table, std::move(base_tx), state),
              root_(root.is_null() ? initialise(tx_) : root), lease_(root_.write(tx_)),
              state_(root_.read(tx_).directory.load(tx_, context_->identity)), writer_(tx_, state_),
              index_(root_.read(tx_).index.load(writer_.tree(index_id))),
              history_(root_.read(tx_).history.load(tx_)),
              pool_(root_.read(tx_).pool.load(writer_.tree(pool_id))),
              interns_(root_.read(tx_).interns.load(writer_.tree(intern_forward_id))),
              intern_values_(root_.read(tx_).intern_values.load(writer_.tree(intern_reverse_id))),
              next_intern_(root_.read(tx_).next_intern.value()) {
            if (next_intern_ == 0) {
                throw base::Damaged(base::Damage::invalid_value);
            }
        }

      public:
        Writer(const Writer &) = delete;
        Writer &operator=(const Writer &) = delete;
        Writer(Writer &&) = delete;
        Writer &operator=(Writer &&) = delete;

        std::optional<InternId> find_intern(KeyView key) {
            open();
            return InternForward::find(writer_.tree(intern_forward_id), interns_, key);
        }

        KeyView interned(InternId id) {
            open();
            const auto read = writer_.tree(intern_reverse_id);
            const auto found = InternReverse::find(read, intern_values_, id);
            if (!found) {
                throw store::InvalidReference(store::ReferenceFault::no_object);
            }
            return bplus_tree::DirectByteKeys<Binding>::view(read, *found);
        }

        InternId intern(KeyView key) {
            open();
            if (const auto found = find_intern(key)) {
                return *found;
            }
            if (next_intern_ == std::numeric_limits<std::uint64_t>::max()) {
                throw store::AllocationRefused(store::AllocationFault::no_room);
            }
            const auto id = InternIdCodec::from_external(next_intern_);
            typename Binding::Mutation operation(writer_);
            const auto canonical = Pool::prepare(operation, pool_id, pool_, key);
            const auto forward = InternForward::prepare_insert(operation, intern_forward_id,
                                                               interns_, canonical.key, id);
            const auto reverse =
                InternReverse::prepare_insert(operation, intern_reverse_id, intern_values_, id,
                                              canonical.key.reference(operation));
            std::move(operation).commit();
            pool_ = canonical.root;
            interns_ = forward.root;
            intern_values_ = reverse.root;
            ++next_intern_;
            return id;
        }

        std::optional<Bytes> get(KeyView key) {
            open();
            const auto found = Index::find(writer_.tree(index_id), index_, key);
            return found ? std::optional(bytes(tx_, *found)) : std::nullopt;
        }

        std::optional<Row> first_at_or_after(KeyView key) {
            open();
            const auto read = writer_.tree(index_id);
            auto cursor = Index::lower_bound(read, index_, key);
            if (cursor.at_end()) {
                return std::nullopt;
            }
            return Row{cursor.key(), bytes(tx_, cursor.value())};
        }

        template <class Visit> void for_prefix(KeyView prefix, Visit &&visit) {
            open();
            const auto read = writer_.tree(index_id);
            auto cursor = Index::lower_bound(read, index_, prefix);
            while (!cursor.at_end() && starts_with(cursor.key(), prefix)) {
                std::invoke(visit, cursor.key(), bytes(tx_, cursor.value()));
                cursor.next();
            }
        }

        void put(KeyView key, Bytes value) {
            open();
            Index::insert_or_assign(writer_, index_id, index_, key, capture(tx_, value));
        }

        bool erase(KeyView key) {
            open();
            return Index::erase(writer_, index_id, index_, key) == bplus_tree::Erasure::erased;
        }

        void record(RecordNumber number, Bytes value) {
            open();
            History::append(tx_, history_, number, capture(tx_, value));
        }

        void abort() {
            open();
            context_->base->abandon(std::move(tx_.base()));
            context_->table.discarded(tx_);
            closed_ = true;
        }

        template <class Hook> View commit(Hook &&before_publication) {
            open();
            const auto read = writer_.tree(index_id);
            auto index_write = Index::StoredRoot::prepare(read, lease_.slot(&Root::index), index_);
            auto state_write =
                Binding::StoredState::prepare(tx_, lease_.slot(&Root::directory), state_);
            auto pool_write = Pool::Tree::StoredRoot::prepare(writer_.tree(pool_id),
                                                              lease_.slot(&Root::pool), pool_);
            auto forward_write = InternForward::StoredRoot::prepare(
                writer_.tree(intern_forward_id), lease_.slot(&Root::interns), interns_);
            auto reverse_write = InternReverse::StoredRoot::prepare(
                writer_.tree(intern_reverse_id), lease_.slot(&Root::intern_values), intern_values_);
            auto next_write = lease_.slot(&Root::next_intern).prepare(Word(next_intern_));
            std::move(state_write).install();
            std::move(index_write).install();
            std::move(pool_write).install();
            std::move(forward_write).install();
            std::move(reverse_write).install();
            std::move(next_write).install();
            const auto saved = tx_.state();
            const auto previous = UnitStorage::anchor(*context_, tx_.base().base());
            const auto generation = tx_.base().number();
            const auto anchor =
                Base::template fixed_ref<Anchor>::create(tx_.base(), [&](Anchor &target) {
                    target.table.store(tx_.base(), saved);
                    target.model = base::NumberAccess::raw(root_.id());
                    target.previous.store(tx_.base(), previous);
                    target.generation = base::NumberAccess::raw(generation);
                });
            tx_.base().set_root(root_slot, anchor.ref);
            const auto published = context_->base->publish(std::move(tx_.base()),
                                                           std::forward<Hook>(before_publication));
            auto result = context_->table.complete(tx_, published, saved);
            closed_ = true;
            return View(context_, std::move(result), root_, anchor.ref);
        }

        View commit() {
            return commit([] {});
        }
    };

    explicit UnitStorage(std::shared_ptr<Base> provider) {
        if (!provider) {
            throw store::InvalidTransaction(store::TransactionFault::wrong_store);
        }
        context_ = std::make_shared<Context>(std::move(provider));
    }

    base::ByteCount payload_limit() const noexcept {
        return storage_detail::value_payload_limit(context_->table.largest_object());
    }

    View latest() const {
        const auto base = context_->base->latest();
        return View(context_, context_->table.hold(base, table_state(*context_, base)),
                    model_root(*context_, base), anchor(*context_, base));
    }

    View latest_from_checkpoint(const generations::Checkpoint &checkpoint) const
        requires requires(const Base &provider) { provider.published_from_checkpoint(checkpoint); }
    {
        const auto base = context_->base->published_from_checkpoint(checkpoint);
        return View(context_, context_->table.hold(base, table_state(*context_, base)),
                    model_root(*context_, base), anchor(*context_, base));
    }

    std::unique_ptr<Writer> begin() {
        auto base_tx = std::make_unique<typename Base::transaction>(context_->base->begin());
        const auto base = base_tx->base();
        const auto state = table_state(*context_, base);
        const auto root = model_root(*context_, base);
        return std::unique_ptr<Writer>(new Writer(context_, std::move(base_tx), state, root));
    }

    std::unique_ptr<Writer> begin_from_checkpoint(const generations::Checkpoint &checkpoint)
        requires requires(Base &provider) { provider.begin_from(checkpoint); }
    {
        auto base_tx =
            std::make_unique<typename Base::transaction>(context_->base->begin_from(checkpoint));
        const auto base = base_tx->base();
        const auto state = table_state(*context_, base);
        const auto root = model_root(*context_, base);
        return std::unique_ptr<Writer>(new Writer(context_, std::move(base_tx), state, root));
    }
};
} // namespace gyldan::engine
