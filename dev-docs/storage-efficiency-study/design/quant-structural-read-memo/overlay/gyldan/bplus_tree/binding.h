#pragma once
#include <array>
#include <bit>
#include <map>
#include <memory>
#include <optional>
#include <type_traits>
#include <utility>
#include <vector>
#include <gyldan/bplus_tree/types.h>
#include <gyldan/srm_count.h>

namespace gyldan::bplus_tree::detail {
// Preparation-only container. MSVC's checked vector allocates an iterator proxy
// in its noexcept default/move constructors. Use fallible range construction
// and swap so injected allocation failures propagate instead of terminating.
template <class T> class Buffer : public std::vector<T> {
    using Base = std::vector<T>;

  public:
    Buffer() : Base(std::initializer_list<T>{}) {}

    Buffer(const Buffer &source) : Base(source.begin(), source.end()) {}

    Buffer(Buffer &&source) : Buffer() {
        this->swap(source);
    }

    Buffer &operator=(Buffer &&source) noexcept {
        this->swap(source);
        return *this;
    }

    Buffer &operator=(const Buffer &source) {
        Base::operator=(source);
        return *this;
    }

    using Base::operator=;
};

template <class S, class V> struct Box {
    static constexpr auto store_type = store::ObjectType::named("bptfield");
    Word size{};
    store::Held<S, V> value;
};

template <class V> V zero_plain() {
    return std::bit_cast<V>(std::array<std::byte, sizeof(V)>{});
}

template <class Read> auto checked_target(Read &&read) {
    try {
        return read();
    } catch (const store::InvalidReference &error) {
        switch (error.fault()) {
        case store::ReferenceFault::null_reference:
        case store::ReferenceFault::no_object:
        case store::ReferenceFault::other_type:
        case store::ReferenceFault::other_size:
        case store::ReferenceFault::other_alignment:
            damaged();
        default:
            throw;
        }
        throw;
    }
}
} // namespace gyldan::bplus_tree::detail

namespace gyldan::store {
template <class S, class V> struct ObjectLayout<bplus_tree::detail::Box<S, V>, S> {
    using Box = bplus_tree::detail::Box<S, V>;

    static void construct(ObjectMemory<Box> memory) {
        if constexpr (std::same_as<Held<S, V>, V>) {
            ::new (static_cast<void *>(LayoutAccess::address(memory)))
                Box{{}, bplus_tree::detail::zero_plain<Held<S, V>>()};
        } else {
            std::construct_at(LayoutAccess::address(memory));
        }
    }

    static void clone(ObjectMemory<Box> memory, const Box &source) {
        construct(memory);
        LayoutAccess::clone_field(LayoutAccess::address(memory)->size, source.size);
        LayoutAccess::clone_field(LayoutAccess::address(memory)->value, source.value);
    }
};
} // namespace gyldan::store

namespace gyldan::bplus_tree {
// Directory is a replaceable persistent slot map. State/root installation is
// owner-controlled; no hidden current transaction and no copied-object table.
template <class S, class Directory> class SlotBinding {
  public:
    using Store = S;
    using Ref = typename S::template fixed_ref<std::byte>;

    struct Identity {};
    enum class AdmissionState { preparing, committed, failed };

    struct Admission {
        AdmissionState state = AdmissionState::preparing;
    };


    // [SRM] Structural read memo. Published views: never invalidated (nodes are
    // immutable below the snapshot mark). Writer: one memo per Writer; leaf and
    // occupancy entries are stamped with an epoch that every Mutation::commit
    // bumps (an owned node may be re-linked in place, RADIX-25). Descriptor
    // entries survive epochs: B+ descriptors are immutable once created.
    struct Memo {
        static constexpr std::size_t leaf_ways = SRM_LEAF_WAYS;
        static constexpr std::size_t node_ways = SRM_NODE_WAYS;
        static_assert((leaf_ways & (leaf_ways - 1)) == 0 && (node_ways & (node_ways - 1)) == 0);
        struct LeafEntry {
            std::uint64_t tag = 0;
            std::uint64_t epoch = 0;
            const void *leaf = nullptr;
        };
        using Location = decltype(std::declval<const Ref &>().srm_location());
        struct NodeEntry {
            std::size_t hash = 0;
            Location ref{};
            Location marker{};
            std::uint64_t level = 0;
            std::uint64_t owner = 0;
            const void *node = nullptr;
        };
        struct OccEntry {
            const void *node = nullptr;
            std::uint64_t epoch = 0;
            std::size_t count = 0;
        };
        std::array<LeafEntry, leaf_ways> leaves{};
        std::array<NodeEntry, node_ways> nodes{};
        std::array<OccEntry, node_ways> occupancy{};
        std::uint64_t epoch = 1;
    };

    template <class View>
    static Ref memo_find(Memo &memo, const View &view, const typename Directory::Root &root,
                         SlotId id) {
        using Map = typename Directory::Map;
        const auto raw = base::NumberAccess::raw(id);
        const auto prefix = raw >> Map::leaf_bits;
        auto &entry = memo.leaves[static_cast<std::size_t>(prefix) & (Memo::leaf_ways - 1)];
        const typename Map::CachedLeaf *leaf = nullptr;
        if (entry.leaf != nullptr && entry.tag == prefix && entry.epoch == memo.epoch) {
            SRM_INC(leaf_hit);
            leaf = static_cast<const typename Map::CachedLeaf *>(entry.leaf);
        } else {
            SRM_INC(leaf_miss);
            leaf = Map::find_leaf(view, root, id);
            if (leaf == nullptr) {
                return Ref{};
            }
            entry = {prefix, memo.epoch, leaf};
        }
        return Map::read_leaf(view, *leaf, id).value_or(Ref{});
    }

    struct State {
        typename Directory::Root directory{};
        SlotId next = SlotId::at(1);
        std::shared_ptr<Identity> identity = std::make_shared<Identity>();
        Ref marker{};
    };
    class Mutation;

    template <class View> class Reader {
        static_assert(std::same_as<View, typename S::published>,
                      "Writer reads must use writer.tree(owner), with epoch checks");
        const View *view_;
        State state_;
        TreeId owner_;
        Memo *memo_ = nullptr;

      public:
        static constexpr bool srm_occupancy = true;

        Reader(const View &view, const State &state, TreeId owner)
            : view_(&view), state_(state), owner_(owner) {
            validate();
        }

        Reader(const View &view, const State &state, TreeId owner, Memo *memo)
            : view_(&view), state_(state), owner_(owner), memo_(memo) {
            validate();
        }

        Memo *srm_memo() const noexcept {
            return SRM_NODE ? memo_ : nullptr;
        }

        Reader(View &&, const State &, TreeId) = delete;

        void validate() const {
            static_cast<void>(view_->number());
        }

        const View &storage() const {
            validate();
            return *view_;
        }

        TreeId owner() const noexcept {
            return owner_;
        }

        const Identity *domain() const noexcept {
            return state_.identity.get();
        }

        Ref domain_reference() const {
            return state_.marker;
        }

        Ref get(SlotId id) const {
            validate();
            SRM_INC(dir_find);
#if SRM_LEAF
            if (memo_ != nullptr) {
                return memo_find(*memo_, *view_, state_.directory, id);
            }
#endif
            return Directory::find(*view_, state_.directory, id).value_or(Ref{});
        }

        std::uint64_t epoch() const {
            validate();
            return 0;
        }
    };

    class Writer {
        friend class Mutation;
        typename S::transaction *tx_;
        State *state_;
        std::map<TreeId, std::uint64_t> epochs_;
        bool preparing_ = false;
#if SRM_WRITER
        std::unique_ptr<Memo> memo_ = std::make_unique<Memo>();
#endif

        Memo *writer_memo() const noexcept {
#if SRM_WRITER
            return memo_.get();
#else
            return nullptr;
#endif
        }

      public:
        Writer(typename S::transaction &tx, State &state) : tx_(&tx), state_(&state) {
            validate();
        }

        Writer(const Writer &) = delete;
        Writer &operator=(const Writer &) = delete;

        void validate() const {
            static_cast<void>(tx_->number());
        }

        typename S::transaction &storage() const {
            validate();
            return *tx_;
        }

        const Identity *domain() const noexcept {
            return state_->identity.get();
        }

        auto identity() const {
            return state_->identity;
        }

        Ref domain_reference() const {
            return state_->marker;
        }

        State snapshot() const {
            validate();
            return *state_;
        }

        class View {
            Writer *writer_;
            TreeId owner_;

          public:
            View(Writer &writer, TreeId owner) : writer_(&writer), owner_(owner) {
                writer.validate();
                writer.epochs_.try_emplace(owner, 0);
            }

            void validate() const {
                writer_->validate();
            }

            static constexpr bool srm_occupancy = true;

            Memo *srm_memo() const noexcept {
                return SRM_NODE ? writer_->writer_memo() : nullptr;
            }

            auto &storage() const {
                return writer_->storage();
            }

            TreeId owner() const noexcept {
                return owner_;
            }

            const Identity *domain() const noexcept {
                return writer_->domain();
            }

            Ref domain_reference() const {
                return writer_->domain_reference();
            }

            Ref get(SlotId id) const {
                validate();
                SRM_INC(dir_find);
#if SRM_LEAF
                if (auto *memo = writer_->writer_memo()) {
                    return memo_find(*memo, storage(), writer_->state_->directory, id);
                }
#endif
                return Directory::find(storage(), writer_->state_->directory, id).value_or(Ref{});
            }

            std::uint64_t epoch() const {
                validate();
                return writer_->epochs_.at(owner_);
            }
        };

        View tree(TreeId owner) {
            return View(*this, owner);
        }
    };

    class Mutation {
        Writer *writer_;
        typename Directory::Batch batch_;
        std::map<SlotId, Ref> pending_;
        std::map<TreeId, std::uint64_t *> touched_;
        std::uint64_t next_;
        Ref marker_;
        std::shared_ptr<Admission> admission_ = std::make_shared<Admission>();
        bool failed_ = false;
        bool committed_ = false;

        void ready() const {
            writer_->validate();
            if (failed_ || committed_) {
                throw InvalidTreeUse(TreeFault::failed_operation);
            }
        }

      public:
        explicit Mutation(Writer &writer)
            : writer_(&writer), batch_(writer.storage(), writer.state_->directory),
              next_(base::NumberAccess::raw(writer.state_->next)), marker_(writer.state_->marker) {
            if (writer.preparing_) {
                throw InvalidTreeUse(TreeFault::interleaved_operation);
            }
            writer.preparing_ = true;
        }

        Mutation(const Mutation &) = delete;
        Mutation &operator=(const Mutation &) = delete;

        ~Mutation() {
            if (!committed_) {
                admission_->state = AdmissionState::failed;
            }
            writer_->preparing_ = false;
        }

        void fail() noexcept {
            failed_ = true;
            admission_->state = AdmissionState::failed;
        }

        auto admission() const {
            return admission_;
        }

        void validate() const {
            ready();
        }

        // Pending slot writes are visible through get(); counts are not memoised.
        static constexpr bool srm_occupancy = false;

        Memo *srm_memo() const noexcept {
            return SRM_NODE ? writer_->writer_memo() : nullptr;
        }

        auto &storage() const {
            ready();
            return writer_->storage();
        }

        const Identity *domain() const noexcept {
            return writer_->domain();
        }

        auto identity() const {
            return writer_->identity();
        }

        Ref domain_reference() const {
            return marker_;
        }

        Ref ensure_domain() {
            ready();
            if (marker_.is_null()) {
                marker_ = SlotBinding::capture(storage(), detail::Word(std::uint64_t{1}));
            }
            return marker_;
        }

        SlotId reserve(ReservationCount count) {
            ready();
            const auto amount = base::NumberAccess::raw(count);
            if (amount == 0) {
                throw InvalidTreeUse(TreeFault::exhausted);
            }
            const auto start = next_;
            next_ = detail::checked_add(next_, amount);
            return SlotId::at(start);
        }

        void touch(TreeId owner) {
            ready();
            auto [at, inserted] = writer_->epochs_.try_emplace(owner, 0);
            static_cast<void>(inserted);
            if (at->second == std::numeric_limits<std::uint64_t>::max()) {
                throw InvalidTreeUse(TreeFault::exhausted);
            }
            touched_.try_emplace(owner, &at->second);
        }

        Ref get(SlotId id) const {
            ready();
            const auto at = pending_.find(id);
            if (at != pending_.end()) {
                return at->second;
            }
            SRM_INC(dir_find);
#if SRM_LEAF
            // Batch never changes existing nodes before commit, so the writer's
            // directory (and the memo stamped with its epoch) is stable here.
            if (auto *memo = writer_->writer_memo()) {
                return memo_find(*memo, storage(), writer_->state_->directory, id);
            }
#endif
            return Directory::find(storage(), writer_->state_->directory, id).value_or(Ref{});
        }

        void set(SlotId id, Ref value) {
            ready();
            try {
                pending_.insert_or_assign(id, value);
                batch_.set(id, value);
            } catch (...) {
                fail();
                throw;
            }
        }

        void clear(SlotId id) {
            set(id, Ref{});
        }

        State prepared_state() const {
            ready();
            return {batch_.prepared_root(), SlotId::at(next_), writer_->state_->identity, marker_};
        }

        void commit() && {
            ready();
            // All fallible work was completed by set/reserve/tree preparation.
            writer_->state_->directory = std::move(batch_).commit();
            if (auto *memo = writer_->writer_memo()) {
                ++memo->epoch;
            }
            writer_->state_->next = SlotId::at(next_);
            writer_->state_->marker = marker_;
            for (const auto &[id, epoch] : touched_) {
                static_cast<void>(id);
                ++*epoch;
            }
            committed_ = true;
            admission_->state = AdmissionState::committed;
        }
    };

    template <class V> static Ref capture(typename S::transaction &tx, const V &value) {
        using Box = detail::Box<S, V>;
        auto made = S::template fixed_ref<Box>::create(tx);
        made.object.slot(&Box::size).store(detail::Word(sizeof(store::Held<S, V>)));
        made.object.slot(&Box::value).store(value);
        return made.ref.template as<std::byte>();
    }

    template <class V, class Context> static V load(const Context &read, Ref ref) {
        if (ref.is_null()) {
            detail::damaged();
        }
        const auto *box = detail::checked_target(
            [&] { return ref.template as<detail::Box<S, V>>().read(read.storage()); });
        if (box->size.value() != sizeof(store::Held<S, V>)) {
            detail::damaged();
        }
        return store::read_held<S, V>(read.storage(), box->value);
    }
};
} // namespace gyldan::bplus_tree
