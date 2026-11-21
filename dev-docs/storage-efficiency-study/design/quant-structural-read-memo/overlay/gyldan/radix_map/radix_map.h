#pragma once
#include <array>
#include <bit>
#include <cstddef>
#include <cstdint>
#include <functional>
#include <limits>
#include <optional>
#include <type_traits>
#include <utility>
#include <map>
#include <tuple>
#include <gyldan/store/concepts.h>
#include <gyldan/radix_map/detail/nodes.h>
#include <gyldan/srm_count.h>

namespace gyldan::radix_map {
namespace testing {
template <class Map> struct Inspect;
}

template <class Ref> struct LeafLocation {
    Ref leaf;
    store::ElementIndex slot;
};

// A custom semantic codec supplies the runtime value that encodes an empty slot.
template <class S, class Value> struct EmptySlot {
    static Value make()
        requires std::same_as<store::Held<S, Value>, Value>
    {
        return detail::PlainZero<Value>{};
    }

    static Value make()
        requires store::RuntimeReferenceFamily<Value>::value
    {
        return Value::null();
    }
};

template <store::AllocationStore S, DenseKey Key, store::HeldValue<S> Value, class Width = Width64>
class RadixMap {
    template <class> friend struct testing::Inspect;
    using Representation = typename Key::representation;
    static constexpr auto width_value = base::NumberAccess::raw(Width::value);
    static_assert(width_value >= 2 && std::has_single_bit(width_value));
    static_assert(width_value <=
                  std::numeric_limits<std::size_t>::max() / sizeof(store::Held<S, Value>));
    static_assert(width_value <= std::numeric_limits<std::size_t>::max() /
                                     sizeof(typename S::template stored_fixed_ref<std::byte>));
    static_assert(std::numeric_limits<Representation>::digits <=
                  std::numeric_limits<std::uint64_t>::digits);
    static constexpr std::size_t fanout = static_cast<std::size_t>(width_value);
    static constexpr unsigned digit_bits = static_cast<unsigned>(std::countr_zero(width_value));
    static constexpr unsigned key_bits =
        static_cast<unsigned>(std::numeric_limits<Representation>::digits);
    using Branch = detail::Branch<S, Width>;
    using Leaf = detail::Leaf<S, Value, Width>;
    using NodeRef = typename S::template fixed_ref<std::byte>;
    using Tx = typename S::transaction;

  public:
    using Level = MapLevel<Key, Width>;
    class StoredRoot;
    using Location = LeafLocation<NodeRef>;

    class Root {
        friend class RadixMap;
        friend class StoredRoot;
        NodeRef node_{};
        Level height_ = Level::none();

        Root(NodeRef node, Level height) noexcept : node_(std::move(node)), height_(height) {}

      public:
        Root() noexcept = default;

        bool is_unallocated() const noexcept {
            return node_.is_null();
        }

        template <class View> bool is_empty(const View &view) const {
            return RadixMap::is_empty(view, *this);
        }

        Level height() const noexcept {
            return height_;
        }

        friend bool operator==(const Root &left, const Root &right) noexcept {
            return left.node_ == right.node_ && left.height_ == right.height_;
        }
    };

    class StoredRoot {
        friend struct store::LayoutAccess;
        typename S::template stored_fixed_ref<std::byte> node_{};
        detail::Word height_{};

        void clone_word(const StoredRoot &source) noexcept {
            store::LayoutAccess::clone_field(node_, source.node_);
            height_ = source.height_;
        }

      public:
        StoredRoot() noexcept = default;
        StoredRoot(const StoredRoot &) = delete;
        StoredRoot &operator=(const StoredRoot &) = delete;

        template <class View> Root load(const View &view) const {
            const auto height = height_.value();
            if (height > base::NumberAccess::raw(Level::highest())) {
                throw base::Damaged(base::Damage::invalid_value);
            }
            Root root(node_.load(view), base::NumberAccess::make<Level>(height));
            validate_root(root);
            if (!root.is_unallocated()) {
                if (root.height_.is_leaf()) {
                    static_cast<void>(open<Leaf>(view, root.node_, root.height_));
                } else {
                    static_cast<void>(open<Branch>(view, root.node_, root.height_));
                }
            }
            return root;
        }

        void store(Tx &tx, const Root &root) {
            validate_root(root);
            // Validation/target admission precede either stored-word change.
            if (!root.is_unallocated()) {
                if (root.height_.is_leaf()) {
                    static_cast<void>(open<Leaf>(tx, root.node_, root.height_));
                } else {
                    static_cast<void>(open<Branch>(tx, root.node_, root.height_));
                }
            }
            node_.store(tx, root.node_);
            height_ = base::NumberAccess::raw(root.height_);
        }

        static auto prepare(Tx &tx, store::FieldSlot<S, StoredRoot> holder, const Root &root) {
            validate_root(root);
            if (!root.is_unallocated()) {
                if (root.height_.is_leaf()) {
                    static_cast<void>(open<Leaf>(tx, root.node_, root.height_));
                } else {
                    static_cast<void>(open<Branch>(tx, root.node_, root.height_));
                }
            }
            return std::tuple{holder.member(&StoredRoot::node_).prepare(root.node_),
                              holder.member(&StoredRoot::height_)
                                  .prepare(detail::Word(base::NumberAccess::raw(root.height_)))};
        }
    };

    // An operation-local preparation overlay. Existing owned nodes are never
    // changed until commit. Published nodes are copied once, and new paths are
    // shared by all changes in this batch. Aborting preparation leaves only
    // unreachable allocations. The writer must remain unchanged and open
    // between preparation and commit, as for Store prepared field tokens.
    class Batch {
        using BranchRef = typename S::template fixed_ref<Branch>;
        using LeafRef = typename S::template fixed_ref<Leaf>;
        using StoredNodeRef = typename S::template stored_fixed_ref<std::byte>;
        using BranchKey = std::pair<std::uint64_t, std::uint64_t>;

        struct BranchPlan {
            store::Created<BranchRef, Branch, S> node;
            std::array<NodeRef, fanout> children{};
        };

        struct LeafPlan {
            store::Created<LeafRef, Leaf, S> node;
            std::array<detail::Word, Leaf::bitmap_words> bitmap{};
        };

        Tx *tx_;
        Root root_;
        enum class Life { preparing, failed, committed };
        Life life_ = Life::preparing;
        std::map<BranchKey, BranchPlan> branches_;
        std::map<std::uint64_t, LeafPlan> leaves_;
        // Keep the last prepared write to each destination. Store requires
        // that the destination remain unchanged until its token is installed.
        template <class KeyType, class Field>
        using Writes = std::map<KeyType, std::optional<store::PreparedWrite<S, Field>>>;
        Writes<std::pair<BranchKey, std::size_t>, StoredNodeRef> links_;
        Writes<std::uint64_t, store::Held<S, Value>> entries_;
        Writes<std::pair<std::uint64_t, std::size_t>, detail::Word> bitmaps_;

        void require_preparing() const {
            if (life_ != Life::preparing) {
                throw InvalidBatchUse(life_ == Life::failed ? BatchFault::failed_preparation
                                                            : BatchFault::already_committed);
            }
            static_cast<void>(tx_->number());
        }

        static BranchKey branch_key(Level level, std::uint64_t index) {
            const auto digit_count = base::NumberAccess::raw(level);
            const auto prefix =
                digit_count * digit_bits >= key_bits ? 0 : index >> (digit_count * digit_bits);
            return {digit_count, prefix};
        }

        BranchPlan &branch(Level level, const NodeRef &at, BranchKey key) {
            auto found = branches_.find(key);
            if (found != branches_.end()) {
                return found->second;
            }
            BranchPlan plan{writable<Branch>(*tx_, at, level)};
            const auto *node = plan.node.ref.read(*tx_);
            for (std::size_t slot = 0; slot < fanout; ++slot) {
                plan.children[slot] = node->children[slot].load(*tx_);
            }
            return branches_.emplace(key, std::move(plan)).first->second;
        }

        void prepare_child(BranchPlan &plan, BranchKey key, std::size_t slot, NodeRef child) {
            links_[{key, slot}].emplace(plan.node.object.slot(&Branch::children)
                                            .element(store::ElementIndex::of(slot))
                                            .prepare(child));
            plan.children[slot] = std::move(child);
        }

        LeafPlan &leaf(const NodeRef &at, std::uint64_t index) {
            const auto prefix = index >> digit_bits;
            auto found = leaves_.find(prefix);
            if (found != leaves_.end()) {
                return found->second;
            }
            LeafPlan plan{writable<Leaf>(*tx_, at, Level::leaf())};
            const auto *node = plan.node.ref.read(*tx_);
            for (std::size_t word = 0; word < Leaf::bitmap_words; ++word) {
                plan.bitmap[word] = node->present[word];
            }
            return leaves_.emplace(prefix, std::move(plan)).first->second;
        }

        NodeRef path(Level level, NodeRef at, std::uint64_t index, const Value &value,
                     bool deleting = false) {
            const auto slot = digit(level, index);
            if (level.is_leaf()) {
                auto &plan = leaf(at, index);
                const auto word = slot / bitmap_bits;
                plan.bitmap[word] = deleting ? plan.bitmap[word].value() & ~bit(slot)
                                             : plan.bitmap[word].value() | bit(slot);
                entries_[index].emplace(plan.node.object.slot(&Leaf::entries)
                                            .element(store::ElementIndex::of(slot))
                                            .prepare(value));
                bitmaps_[{index >> digit_bits, word}].emplace(
                    plan.node.object.slot(&Leaf::present)
                        .element(store::ElementIndex::of(word))
                        .prepare(plan.bitmap[word]));
                return plan.node.ref.template as<std::byte>();
            }
            const auto key = branch_key(level, index);
            auto &plan = branch(level, at, key);
            auto child = path(level.below(), plan.children[slot], index, value, deleting);
            if (child != plan.children[slot]) {
                prepare_child(plan, key, slot, std::move(child));
            }
            return plan.node.ref.template as<std::byte>();
        }

        bool contains_prepared(Key key) const {
            const auto index = index_of(key);
            if (!holds(root_.height_, index)) {
                return false;
            }
            auto level = root_.height_;
            auto at = root_.node_;
            while (!level.is_leaf()) {
                const auto slot = digit(level, index);
                const auto plan = branches_.find(branch_key(level, index));
                at = plan != branches_.end()
                         ? plan->second.children[slot]
                         : open<Branch>(*tx_, at, level)->children[slot].load(*tx_);
                if (at.is_null()) {
                    return false;
                }
                level = level.below();
            }
            const auto plan = leaves_.find(index >> digit_bits);
            const auto slot = digit(Level::leaf(), index);
            return plan != leaves_.end()
                       ? (plan->second.bitmap[slot / bitmap_bits].value() & bit(slot)) != 0
                       : present(*open<Leaf>(*tx_, at, level), slot);
        }

      public:
        Batch(Tx &tx, const Root &root) : tx_(&tx), root_(root) {
            static_cast<void>(tx.number());
            validate_root(root);
            if (!root.is_unallocated()) {
                if (root.height_.is_leaf()) {
                    static_cast<void>(open<Leaf>(tx, root.node_, root.height_));
                } else {
                    static_cast<void>(open<Branch>(tx, root.node_, root.height_));
                }
            }
        }

        Batch(const Batch &) = delete;
        Batch &operator=(const Batch &) = delete;

        void set(Key key, const Value &value) {
            require_preparing();
            try {
                const auto index = index_of(key);
                auto needed = Level::leaf();
                while (!holds(needed, index)) {
                    needed = needed.above();
                }
                if (root_.is_unallocated()) {
                    root_ = Root(NodeRef::null(), needed);
                }
                while (root_.height_ < needed) {
                    const auto above = root_.height_.above();
                    const auto branch_slot = branch_key(above, 0);
                    auto &plan = branch(above, NodeRef::null(), branch_slot);
                    prepare_child(plan, branch_slot, 0, root_.node_);
                    root_ = Root(plan.node.ref.template as<std::byte>(), above);
                }
                root_ = Root(path(root_.height_, root_.node_, index, value), root_.height_);
            } catch (...) {
                life_ = Life::failed;
                throw;
            }
        }

        const Root &prepared_root() const {
            require_preparing();
            return root_;
        }

        // Consult preparation mirrors as well as untouched stored nodes. The
        // physical root may not contain pending links or presence bits yet.
        bool contains(Key key) const {
            require_preparing();
            return contains_prepared(key);
        }

        Removal remove(Key key)
            requires requires {
                { EmptySlot<S, Value>::make() } -> std::same_as<Value>;
            }
        {
            require_preparing();
            try {
                if (!contains_prepared(key)) {
                    return Removal::absent;
                }
                root_ = Root(path(root_.height_, root_.node_, index_of(key),
                                  EmptySlot<S, Value>::make(), true),
                             root_.height_);
                return Removal::removed;
            } catch (...) {
                life_ = Life::failed;
                throw;
            }
        }

        Location prepared_location(Key key) const {
            require_preparing();
            const auto index = index_of(key);
            const auto found = leaves_.find(index >> digit_bits);
            if (found == leaves_.end()) {
                throw InvalidBatchUse(BatchFault::key_not_prepared);
            }
            const auto slot = digit(Level::leaf(), index);
            if ((found->second.bitmap[slot / bitmap_bits].value() & bit(slot)) == 0) {
                throw InvalidBatchUse(BatchFault::key_not_prepared);
            }
            return {found->second.node.ref.template as<std::byte>(), store::ElementIndex::of(slot)};
        }

        Root commit() && noexcept {
            if (life_ != Life::preparing) {
                std::terminate();
            }
            for (auto &link : links_) {
                std::move(*link.second).install();
            }
            for (auto &entry : entries_) {
                std::move(*entry.second).install();
            }
            for (auto &bitmap : bitmaps_) {
                std::move(*bitmap.second).install();
            }
            life_ = Life::committed;
            return root_;
        }
    };

    struct Removed {
        Root root;
        Removal removal;
    };

    static Root empty() noexcept {
        return {};
    }

    // A locator borrows a physical leaf version. It is useful for immutable
    // append-only entries; owners retain its fixed reference, and must not
    // remove/overwrite the referenced slot while relying on that locator.
    template <class View>
    static store::ReadValue<S, Value> read_at(const View &view, const Location &location) {
        static_cast<void>(view.number());
        if (location.leaf.is_null()) {
            throw base::Damaged(base::Damage::inconsistent);
        }
        const auto *leaf = open<Leaf>(view, location.leaf, Level::leaf());
        const auto slot = base::NumberAccess::raw(location.slot);
        if (slot >= fanout || !present(*leaf, static_cast<std::size_t>(slot))) {
            throw base::Damaged(base::Damage::inconsistent);
        }
        return store::read_held<S, Value>(view, leaf->entries[static_cast<std::size_t>(slot)]);
    }

    // [SRM] Leaf-span API. find_leaf performs exactly find()'s validation down
    // to the leaf; read_leaf performs find()'s presence test and entry read.
    // find(v,r,k) == (leaf = find_leaf(v,r,k)) ? read_leaf(v,*leaf,k) : nullopt.
    using CachedLeaf = Leaf;
    static constexpr unsigned leaf_bits = digit_bits;

    template <class View>
    static const Leaf *find_leaf(const View &view, const Root &root, Key key) {
        SRM_INC(radix_find);
        static_cast<void>(view.number());
        validate_root(root);
        const auto index = index_of(key);
        if (!holds(root.height_, index)) {
            if (!root.is_unallocated()) {
                if (root.height_.is_leaf()) {
                    static_cast<void>(open<Leaf>(view, root.node_, root.height_));
                } else {
                    static_cast<void>(open<Branch>(view, root.node_, root.height_));
                }
            }
            return nullptr;
        }
        NodeRef at = root.node_;
        Level level = root.height_;
        while (!level.is_leaf()) {
            const auto *node = open<Branch>(view, at, level);
            at = node->children[digit(level, index)].load(view);
            if (at.is_null()) {
                return nullptr;
            }
            level = level.below();
        }
        return open<Leaf>(view, at, level);
    }

    template <class View>
    static std::optional<Value> read_leaf(const View &view, const Leaf &leaf, Key key) {
        const auto slot = digit(Level::leaf(), index_of(key));
        if (!present(leaf, slot)) {
            return std::nullopt;
        }
        if constexpr (!std::same_as<store::Held<S, Value>, Value>) {
            return store::read_held<S, Value>(view, leaf.entries[slot]);
        } else {
            return std::optional<Value>(std::in_place, detail::PlainCopy<Value>{leaf.entries[slot]});
        }
    }

    template <class View>
    static std::optional<Value> find(const View &view, const Root &root, Key key) {
        SRM_INC(radix_find);
        static_cast<void>(view.number());
        validate_root(root);
        const auto index = index_of(key);
        if (!holds(root.height_, index)) {
            if (!root.is_unallocated()) {
                if (root.height_.is_leaf()) {
                    static_cast<void>(open<Leaf>(view, root.node_, root.height_));
                } else {
                    static_cast<void>(open<Branch>(view, root.node_, root.height_));
                }
            }
            return std::nullopt;
        }
        NodeRef at = root.node_;
        Level level = root.height_;
        while (!level.is_leaf()) {
            const auto *node = open<Branch>(view, at, level);
            at = node->children[digit(level, index)].load(view);
            if (at.is_null()) {
                return std::nullopt;
            }
            level = level.below();
        }
        const auto *leaf = open<Leaf>(view, at, level);
        const auto slot = digit(level, index);
        if (!present(*leaf, slot)) {
            return std::nullopt;
        }
        if constexpr (!std::same_as<store::Held<S, Value>, Value>) {
            return store::read_held<S, Value>(view, leaf->entries[slot]);
        } else {
            return std::optional<Value>(std::in_place,
                                        detail::PlainCopy<Value>{leaf->entries[slot]});
        }
    }

    template <class View, class Visit>
    static void for_each(const View &view, const Root &root, Visit &&visit) {
        static_cast<void>(view.number());
        validate_root(root);
        if (!root.is_unallocated()) {
            visit_node(view, root.node_, root.height_, 0, visit);
        }
    }

    template <class View> static bool is_empty(const View &view, const Root &root) {
        static_cast<void>(view.number());
        validate_root(root);
        return root.is_unallocated() || !has_entry(view, root.node_, root.height_);
    }

    static Root set(Tx &tx, const Root &root, Key key, const Value &value) {
        validate_root(root);
        const auto index = index_of(key);
        Root grown = grow(tx, root, index);
        auto put = [&](const store::WriteLease<Leaf, S> &lease, const Leaf &leaf,
                       std::size_t slot) {
            const auto word_index = slot / bitmap_bits;
            detail::Word bitmap(leaf.present[word_index].value() | bit(slot));
            auto entry =
                lease.slot(&Leaf::entries).element(store::ElementIndex::of(slot)).prepare(value);
            auto presence = lease.slot(&Leaf::present)
                                .element(store::ElementIndex::of(word_index))
                                .prepare(bitmap);
            std::move(entry).install();
            std::move(presence).install();
        };
        return Root(update(tx, grown.node_, grown.height_, index, put), grown.height_);
    }

    static Removed remove(Tx &tx, const Root &root, Key key)
        requires requires {
            { EmptySlot<S, Value>::make() } -> std::same_as<Value>;
        }
    {
        if (!find(tx, root, key)) {
            return {root, Removal::absent};
        }
        auto clear = [&](const store::WriteLease<Leaf, S> &lease, const Leaf &leaf,
                         std::size_t slot) {
            const auto word_index = slot / bitmap_bits;
            detail::Word bitmap(leaf.present[word_index].value() & ~bit(slot));
            const Value empty = EmptySlot<S, Value>::make();
            auto entry =
                lease.slot(&Leaf::entries).element(store::ElementIndex::of(slot)).prepare(empty);
            auto presence = lease.slot(&Leaf::present)
                                .element(store::ElementIndex::of(word_index))
                                .prepare(bitmap);
            std::move(entry).install();
            std::move(presence).install();
        };
        return {Root(update(tx, root.node_, root.height_, index_of(key), clear), root.height_),
                Removal::removed};
    }

  private:
    static const NodeRef &node_of(const Root &root) noexcept {
        return root.node_;
    }

    static Root root_from(NodeRef node, Level height) noexcept {
        return Root(std::move(node), height);
    }

    static constexpr std::size_t bitmap_bits = std::numeric_limits<std::uint64_t>::digits;

    static constexpr std::uint64_t index_of(Key key) noexcept {
        return base::NumberAccess::raw(key);
    }

    static Key key_of(std::uint64_t index) noexcept {
        return base::NumberAccess::make<Key>(static_cast<Representation>(index));
    }

    static constexpr unsigned shift(Level level) noexcept {
        return static_cast<unsigned>((base::NumberAccess::raw(level) - 1) * digit_bits);
    }

    static constexpr std::size_t digit(Level level, std::uint64_t index) noexcept {
        return static_cast<std::size_t>((index >> shift(level)) & (width_value - 1));
    }

    static constexpr bool holds(Level height, std::uint64_t index) noexcept {
        if (height.is_none()) {
            return false;
        }
        const auto used = base::NumberAccess::raw(height) * digit_bits;
        return used >= key_bits || (index >> static_cast<unsigned>(used)) == 0;
    }

    static constexpr std::uint64_t bit(std::size_t slot) noexcept {
        return std::uint64_t{1} << (slot % bitmap_bits);
    }

    static bool present(const Leaf &leaf, std::size_t slot) noexcept {
        return (leaf.present[slot / bitmap_bits].value() & bit(slot)) != 0;
    }

    static void validate_root(const Root &root) {
        if (root.height_ > Level::highest()) {
            throw base::Damaged(base::Damage::invalid_value);
        }
        if (root.node_.is_null() != root.height_.is_none()) {
            throw base::Damaged(base::Damage::inconsistent);
        }
    }

    template <class Node, class View>
    static const Node *open(const View &view, const NodeRef &at, Level level) {
        SRM_INC(radix_open);
        const auto bytes = at.read_bytes(view);
        if (bytes.size() < sizeof(detail::Header)) {
            throw base::Damaged(base::Damage::cut_short);
        }
        detail::Header header;
        std::memcpy(&header, bytes.data(), sizeof(header));
        const auto kind = header.kind.value();
        if (kind != static_cast<std::uint64_t>(detail::Kind::leaf) &&
            kind != static_cast<std::uint64_t>(detail::Kind::branch)) {
            throw base::Damaged(base::Damage::unknown_kind);
        }
        constexpr auto expected =
            std::same_as<Node, Leaf> ? detail::Kind::leaf : detail::Kind::branch;
        if (kind != static_cast<std::uint64_t>(expected) ||
            header.level.value() != base::NumberAccess::raw(level) ||
            header.entry_size.value() != base::NumberAccess::raw(Node::entry_size)) {
            throw base::Damaged(base::Damage::inconsistent);
        }
        if (header.created.value() ==
                base::NumberAccess::raw(store::TransactionNumber::initial()) ||
            header.created.value() > base::NumberAccess::raw(view.number())) {
            throw base::Damaged(base::Damage::invalid_value);
        }
        if (bytes.size() != sizeof(Node) ||
            reinterpret_cast<std::uintptr_t>(bytes.data()) % alignof(Node) != 0) {
            throw base::Damaged(base::Damage::inconsistent);
        }
        // Map factories establish the real Node/subobject lifetimes. The
        // provider admits one bounded allocation; format validation precedes
        // interpreting its body. No unchecked header-prefix read is needed.
        const Node *node = std::launder(reinterpret_cast<const Node *>(bytes.data()));
        if constexpr (std::same_as<Node, Leaf> && fanout % bitmap_bits != 0) {
            constexpr auto mask = (std::uint64_t{1} << (fanout % bitmap_bits)) - 1;
            if ((node->present[Leaf::bitmap_words - 1].value() & ~mask) != 0) {
                throw base::Damaged(base::Damage::invalid_value);
            }
        }
        return node;
    }

    template <class Node> static auto fresh(Tx &tx, Level level) {
        using Ref = typename S::template fixed_ref<Node>;
        return Ref::create(tx, [&](Node &node) {
            constexpr auto kind =
                std::same_as<Node, Leaf> ? detail::Kind::leaf : detail::Kind::branch;
            node.header.stamp(kind, level, Node::entry_size, tx.number());
        });
    }

    template <class Node> static auto writable(Tx &tx, const NodeRef &at, Level level) {
        using Ref = typename S::template fixed_ref<Node>;
        if (at.is_null()) {
            return fresh<Node>(tx, level);
        }
        const Node *source = open<Node>(tx, at, level);
        if (source->header.created.value() == base::NumberAccess::raw(tx.number())) {
            const Ref ref = at.template as<Node>();
            return store::Created<Ref, Node, S>{ref, ref.write(tx)};
        }
        auto copy = fresh<Node>(tx, level);
        if constexpr (std::same_as<Node, Branch>) {
            for (std::size_t slot = 0; slot < fanout; ++slot) {
                copy.object.slot(&Branch::children)
                    .element(store::ElementIndex::of(slot))
                    .store(source->children[slot].load(tx));
            }
        } else {
            for (std::size_t slot = 0; slot < fanout; ++slot) {
                if (present(*source, slot)) {
                    copy.object.slot(&Leaf::entries)
                        .element(store::ElementIndex::of(slot))
                        .store(store::read_held<S, Value>(tx, source->entries[slot]));
                }
            }
            for (std::size_t word = 0; word < Leaf::bitmap_words; ++word) {
                copy.object.slot(&Leaf::present)
                    .element(store::ElementIndex::of(word))
                    .store(source->present[word]);
            }
        }
        return copy;
    }

    template <class Change>
    static NodeRef update(Tx &tx, const NodeRef &at, Level level, std::uint64_t index,
                          Change &change) {
        const auto slot = digit(level, index);
        if (level.is_leaf()) {
            auto leaf = writable<Leaf>(tx, at, level);
            std::invoke(change, leaf.object, *leaf.ref.read(tx), slot);
            return leaf.ref.template as<std::byte>();
        }
        auto branch = writable<Branch>(tx, at, level);
        const NodeRef child = branch.ref.read(tx)->children[slot].load(tx);
        const NodeRef updated = update(tx, child, level.below(), index, change);
        if (updated != child) {
            // If this can change a reachable own node, everything below it was
            // newly allocated and remains unreachable until this one link.
            auto link = branch.object.slot(&Branch::children)
                            .element(store::ElementIndex::of(slot))
                            .prepare(updated);
            std::move(link).install();
        }
        return branch.ref.template as<std::byte>();
    }

    static Root grow(Tx &tx, const Root &root, std::uint64_t index) {
        if (root.is_unallocated()) {
            Level height = Level::leaf();
            while (!holds(height, index)) {
                height = height.above();
            }
            return Root(NodeRef::null(), height); // private preparation state
        }
        Root grown = root;
        while (!holds(grown.height_, index)) {
            const Level above = grown.height_.above();
            auto node = fresh<Branch>(tx, above);
            node.object.slot(&Branch::children)
                .element(store::ElementIndex::of(0))
                .store(grown.node_);
            grown = Root(node.ref.template as<std::byte>(), above);
        }
        return grown;
    }

    static std::size_t legal_digits(Level level) noexcept {
        const auto remaining = key_bits - shift(level);
        return remaining >= digit_bits ? fanout
                                       : static_cast<std::size_t>(std::uint64_t{1} << remaining);
    }

    template <class View, class Visit>
    static void visit_node(const View &view, const NodeRef &at, Level level, std::uint64_t prefix,
                           Visit &visit) {
        if (level.is_leaf()) {
            const Leaf *leaf = open<Leaf>(view, at, level);
            for (std::size_t slot = 0; slot < fanout; ++slot) {
                if (present(*leaf, slot)) {
                    if (slot >= legal_digits(level)) {
                        throw base::Damaged(base::Damage::invalid_value);
                    }
                    std::invoke(visit, key_of(prefix | slot),
                                store::read_held<S, Value>(view, leaf->entries[slot]));
                }
            }
            return;
        }
        const Branch *node = open<Branch>(view, at, level);
        for (std::size_t slot = 0; slot < fanout; ++slot) {
            const NodeRef child = node->children[slot].load(view);
            if (!child.is_null()) {
                if (slot >= legal_digits(level)) {
                    throw base::Damaged(base::Damage::invalid_value);
                }
                visit_node(view, child, level.below(),
                           prefix | (static_cast<std::uint64_t>(slot) << shift(level)), visit);
            }
        }
    }

    template <class View> static bool has_entry(const View &view, const NodeRef &at, Level level) {
        if (level.is_leaf()) {
            const Leaf *leaf = open<Leaf>(view, at, level);
            for (std::size_t slot = 0; slot < fanout; ++slot) {
                if (present(*leaf, slot)) {
                    if (slot >= legal_digits(level)) {
                        throw base::Damaged(base::Damage::invalid_value);
                    }
                    return true;
                }
            }
            return false;
        }
        const Branch *node = open<Branch>(view, at, level);
        for (std::size_t slot = 0; slot < fanout; ++slot) {
            const NodeRef child = node->children[slot].load(view);
            if (!child.is_null()) {
                if (slot >= legal_digits(level)) {
                    throw base::Damaged(base::Damage::invalid_value);
                }
                if (has_entry(view, child, level.below())) {
                    return true;
                }
            }
        }
        return false;
    }
};
} // namespace gyldan::radix_map

namespace gyldan::base {
template <class Ref> struct holds_no_address<radix_map::LeafLocation<Ref>> : std::false_type {};
} // namespace gyldan::base
