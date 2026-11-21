"""Builds the structural-read-memo prototype overlay from unmodified copies in orig/.

Workspace headers are never written: orig/ holds verbatim copies, overlay/ the patched
versions that the bench puts first on the include path. Every patch is an exact,
asserted string replacement so a drift in the source fails loudly.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def patch(rel, edits):
    src = open(os.path.join(HERE, "orig", rel), encoding="utf-8").read()
    for old, new in edits:
        n = src.count(old)
        if n != 1:
            sys.exit(f"{rel}: expected 1 match, found {n}:\n{old[:200]}")
        src = src.replace(old, new)
    out = os.path.join(HERE, "overlay", rel)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(src)
    print("patched", rel, len(edits), "edits")


# ---------------------------------------------------------------- radix_map.h
patch("gyldan/radix_map/radix_map.h", [
    ("#include <gyldan/radix_map/detail/nodes.h>\n",
     "#include <gyldan/radix_map/detail/nodes.h>\n#include <gyldan/srm_count.h>\n"),
    ("""    template <class View>
    static std::optional<Value> find(const View &view, const Root &root, Key key) {
        static_cast<void>(view.number());""",
     """    // [SRM] Leaf-span API. find_leaf performs exactly find()'s validation down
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
        static_cast<void>(view.number());"""),
    ("""    static const Node *open(const View &view, const NodeRef &at, Level level) {
        const auto bytes = at.read_bytes(view);""",
     """    static const Node *open(const View &view, const NodeRef &at, Level level) {
        SRM_INC(radix_open);
        const auto bytes = at.read_bytes(view);"""),
])

# ---------------------------------------------------------------- object_table/reference.h
patch("gyldan/object_table/reference.h", [
    ("""    friend bool operator==(const FixedRef &a, const FixedRef &b) noexcept {
        return a.location_ == b.location_;
    }
""",
     """    friend bool operator==(const FixedRef &a, const FixedRef &b) noexcept {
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
"""),
])

# ---------------------------------------------------------------- reference_keys.h
patch("gyldan/bplus_tree/reference_keys.h", [
    ("#include <gyldan/bplus_tree/binding.h>\n",
     "#include <gyldan/bplus_tree/binding.h>\n#include <gyldan/srm_count.h>\n"),
    ("""KeyView key_bytes(const Context &context, typename B::Ref key, std::uint64_t tag) {
    if (key.is_null()) {""",
     """KeyView key_bytes(const Context &context, typename B::Ref key, std::uint64_t tag) {
    SRM_INC(key_read);
    if (key.is_null()) {"""),
])

# ---------------------------------------------------------------- binding.h
MEMO = """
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
"""

patch("gyldan/bplus_tree/binding.h", [
    ("#include <bit>\n", "#include <array>\n#include <bit>\n"),
    ("#include <gyldan/bplus_tree/types.h>\n",
     "#include <gyldan/bplus_tree/types.h>\n#include <gyldan/srm_count.h>\n"),
    ("""    struct State {
        typename Directory::Root directory{};""",
     MEMO + """
    struct State {
        typename Directory::Root directory{};"""),
    # Reader: optional memo
    ("""        const View *view_;
        State state_;
        TreeId owner_;

      public:
        Reader(const View &view, const State &state, TreeId owner)
            : view_(&view), state_(state), owner_(owner) {
            validate();
        }
""",
     """        const View *view_;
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
"""),
    ("""        Ref get(SlotId id) const {
            validate();
            return Directory::find(*view_, state_.directory, id).value_or(Ref{});
        }

        std::uint64_t epoch() const {
            validate();
            return 0;
        }
    };""",
     """        Ref get(SlotId id) const {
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
    };"""),
    # Writer owns a memo
    ("""        typename S::transaction *tx_;
        State *state_;
        std::map<TreeId, std::uint64_t> epochs_;
        bool preparing_ = false;
""",
     """        typename S::transaction *tx_;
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
"""),
    ("""            void validate() const {
                writer_->validate();
            }

            auto &storage() const {
                return writer_->storage();
            }
""",
     """            void validate() const {
                writer_->validate();
            }

            static constexpr bool srm_occupancy = true;

            Memo *srm_memo() const noexcept {
                return SRM_NODE ? writer_->writer_memo() : nullptr;
            }

            auto &storage() const {
                return writer_->storage();
            }
"""),
    ("""            Ref get(SlotId id) const {
                validate();
                return Directory::find(storage(), writer_->state_->directory, id).value_or(Ref{});
            }""",
     """            Ref get(SlotId id) const {
                validate();
                SRM_INC(dir_find);
#if SRM_LEAF
                if (auto *memo = writer_->writer_memo()) {
                    return memo_find(*memo, storage(), writer_->state_->directory, id);
                }
#endif
                return Directory::find(storage(), writer_->state_->directory, id).value_or(Ref{});
            }"""),
    # Mutation
    ("""        void validate() const {
            ready();
        }

        auto &storage() const {
            ready();
            return writer_->storage();
        }
""",
     """        void validate() const {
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
"""),
    ("""            const auto at = pending_.find(id);
            if (at != pending_.end()) {
                return at->second;
            }
            return Directory::find(storage(), writer_->state_->directory, id).value_or(Ref{});""",
     """            const auto at = pending_.find(id);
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
            return Directory::find(storage(), writer_->state_->directory, id).value_or(Ref{});"""),
    ("""            writer_->state_->directory = std::move(batch_).commit();
            writer_->state_->next = SlotId::at(next_);""",
     """            writer_->state_->directory = std::move(batch_).commit();
            if (auto *memo = writer_->writer_memo()) {
                ++memo->epoch;
            }
            writer_->state_->next = SlotId::at(next_);"""),
])

# ---------------------------------------------------------------- bplus_tree.h
patch("gyldan/bplus_tree/bplus_tree.h", [
    ("#include <gyldan/bplus_tree/nodes.h>\n",
     "#include <gyldan/bplus_tree/nodes.h>\n#include <gyldan/srm_count.h>\n"),
    ("""        if (ref.is_null() || level > 63) {
            detail::damaged();
        }
        const auto *node = detail::checked_target([&] { return ref.read(context.storage()); });""",
     """        if (ref.is_null() || level > 63) {
            detail::damaged();
        }
        typename B::Memo::NodeEntry *memo_entry = nullptr;
        std::size_t memo_hash = 0;
        if constexpr (requires { context.srm_memo(); }) {
            if (auto *memo = context.srm_memo()) {
                memo_hash = ref.srm_hash();
                memo_entry = &memo->nodes[(memo_hash ^ (memo_hash >> 17)) & (B::Memo::node_ways - 1)];
                if (memo_entry->node != nullptr && memo_entry->hash == memo_hash &&
                    memo_entry->level == level &&
                    memo_entry->owner == base::NumberAccess::raw(owner) &&
                    memo_entry->ref == ref.srm_location() &&
                    memo_entry->marker == context.domain_reference().srm_location()) {
                    SRM_INC(node_hit);
                    return static_cast<const Node *>(memo_entry->node);
                }
            }
        }
        SRM_INC(bpt_open);
        const auto *node = detail::checked_target([&] { return ref.read(context.storage()); });"""),
    ("""            node->first.value() > std::numeric_limits<std::uint64_t>::max() - positions) {
            detail::damaged();
        }
        return node;
    }""",
     """            node->first.value() > std::numeric_limits<std::uint64_t>::max() - positions) {
            detail::damaged();
        }
        if (memo_entry != nullptr) {
            *memo_entry = {memo_hash, ref.srm_location(), context.domain_reference().srm_location(),
                           level, base::NumberAccess::raw(owner), node};
        }
        return node;
    }"""),
    ("""    static std::size_t occupancy(const Context &context, const Node &node) {
        const auto count =
            B::template load<detail::Word>(context, context.get(position(node, 0))).value();
        if (count > (node.level.value() == 0 ? leaf_capacity : branch_capacity)) {
            detail::damaged();
        }
        return static_cast<std::size_t>(count);
    }""",
     """    static std::size_t occupancy(const Context &context, const Node &node) {
        typename B::Memo::OccEntry *memo_entry = nullptr;
        typename B::Memo *memo = nullptr;
        if constexpr (requires { context.srm_memo(); }) {
            if constexpr (Context::srm_occupancy) {
                memo = context.srm_memo();
            }
        }
        if (memo != nullptr) {
            const auto h = reinterpret_cast<std::uintptr_t>(&node) >> 3;
            memo_entry = &memo->occupancy[(h ^ (h >> 9)) & (B::Memo::node_ways - 1)];
            if (memo_entry->node == &node && memo_entry->epoch == memo->epoch) {
                SRM_INC(occ_hit);
                return memo_entry->count;
            }
        }
        SRM_INC(occ_read);
        const auto count =
            B::template load<detail::Word>(context, context.get(position(node, 0))).value();
        if (count > (node.level.value() == 0 ? leaf_capacity : branch_capacity)) {
            detail::damaged();
        }
        if (memo_entry != nullptr) {
            *memo_entry = {&node, memo->epoch, static_cast<std::size_t>(count)};
        }
        return static_cast<std::size_t>(count);
    }"""),
])

# ---------------------------------------------------------------- engine/storage.h
VIEW_MEMO = """      public:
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
"""

patch("gyldan/engine/storage.h", [
    ("#include <gyldan/engine/errors.h>\n",
     "#include <gyldan/engine/errors.h>\n#include <gyldan/srm_count.h>\n"),
    ("""            : context_(std::move(context)), view_(std::move(view)), root_(root), anchor_(anchor) {}

      public:
        bool empty() const noexcept {""",
     """            : context_(std::move(context)), view_(std::move(view)), root_(root), anchor_(anchor) {}

""" + VIEW_MEMO + """        bool empty() const noexcept {"""),
    # find_intern
    ("""            const auto &root = root_.read(view_);
            const auto state = root.directory.load(view_, context_->identity);
            typename Binding::template Reader<typename Store::published> read(view_, state,
                                                                              intern_forward_id);
            return InternForward::find(read, root.interns.load(read), key);""",
     """            const auto &root = decoded_root();
            const auto state = directory_state(root);
            typename Binding::template Reader<typename Store::published> read(
                view_, state, intern_forward_id, binding_memo());
            return InternForward::find(
                read, tree_root<InternForward>(&Memo::interns, root.interns, read), key);"""),
    # interned
    ("""            const auto &root = root_.read(view_);
            const auto state = root.directory.load(view_, context_->identity);
            typename Binding::template Reader<typename Store::published> read(view_, state,
                                                                              intern_reverse_id);
            const auto found = InternReverse::find(read, root.intern_values.load(read), id);""",
     """            const auto &root = decoded_root();
            const auto state = directory_state(root);
            typename Binding::template Reader<typename Store::published> read(
                view_, state, intern_reverse_id, binding_memo());
            const auto found = InternReverse::find(
                read, tree_root<InternReverse>(&Memo::intern_values, root.intern_values, read), id);"""),
    # get
    ("""            const auto &root = root_.read(view_);
            const auto state = root.directory.load(view_, context_->identity);
            typename Binding::template Reader<typename Store::published> read(view_, state,
                                                                              index_id);
            const auto found = Index::find(read, root.index.load(read), key);""",
     """            const auto &root = decoded_root();
            const auto state = directory_state(root);
            typename Binding::template Reader<typename Store::published> read(
                view_, state, index_id, binding_memo());
            const auto found =
                Index::find(read, tree_root<Index>(&Memo::index, root.index, read), key);"""),
    # first_at_or_after
    ("""            const auto &root = root_.read(view_);
            const auto state = root.directory.load(view_, context_->identity);
            typename Binding::template Reader<typename Store::published> read(view_, state,
                                                                              index_id);
            auto cursor = Index::lower_bound(read, root.index.load(read), key);""",
     """            const auto &root = decoded_root();
            const auto state = directory_state(root);
            typename Binding::template Reader<typename Store::published> read(
                view_, state, index_id, binding_memo());
            const auto tree = tree_root<Index>(&Memo::index, root.index, read);
            auto cursor = Index::lower_bound(read, tree, key);"""),
    # for_prefix
    ("""            const auto &root = root_.read(view_);
            const auto state = root.directory.load(view_, context_->identity);
            typename Binding::template Reader<typename Store::published> read(view_, state,
                                                                              index_id);
            auto cursor = Index::lower_bound(read, root.index.load(read), prefix);""",
     """            const auto &root = decoded_root();
            const auto state = directory_state(root);
            typename Binding::template Reader<typename Store::published> read(
                view_, state, index_id, binding_memo());
            const auto tree = tree_root<Index>(&Memo::index, root.index, read);
            auto cursor = Index::lower_bound(read, tree, prefix);"""),
])
print("ok")
