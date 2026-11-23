"""Build scratch overlays of five workspace headers (read-only copies in orig/).

ov_base/  : original code + counters only (the "before" build)
ov_patch/ : counters + the writer-mutation-amplification changes (the "after" build):
  B1 prepare_with reuses the path images (no discarded path(), no insert_node re-image)
  B2 lower() searches the image instead of re-reading key slots through the Mutation
  B3 write() diffs against the image baseline; it issues exactly the set() calls that
     set_if_changed would have issued, in the same order, without the 130 gets
  B4 unchanged ancestors are not re-written (old write() of an unchanged node was a no-op)
  R1 RadixMap::Batch mirrors branch children lazily, per digit
  R2 RadixMap::writable copies a published node by clone-then-restamp (ObjectLayout clone)
The workspace is never modified.
"""
import pathlib

HERE = pathlib.Path(__file__).parent
ORIG = HERE / 'orig'


def load(name):
    return (ORIG / name).read_text(encoding='utf-8').replace('\r\n', '\n')


class Doc:
    def __init__(self, text):
        self.s = text

    def rep(self, old, new, count=1):
        n = self.s.count(old)
        assert n == count, (old[:120], n)
        self.s = self.s.replace(old, new)


def write(root, rel, text):
    p = HERE / root / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding='utf-8', newline='\n')


# ---------------------------------------------------------------- allocation.h
def allocation():
    d = Doc(load('allocation.h'))
    d.rep('#include <gyldan/store/layout.h>\n',
          '#include <gyldan/store/layout.h>\n#include <qwm_count.h>\n')
    d.rep('''             store::ObjectType type = store::ObjectType::none()) {
''', '''             store::ObjectType type = store::ObjectType::none()) {
        qwm::Timer qwm_timer(qwm::c.alloc_ns);
''')
    d.rep('''                    header->valid = std::uint64_t{1};
''', '''                    header->valid = std::uint64_t{1};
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
''')
    return d.s


# ---------------------------------------------------------------- table_store.h
def table_store():
    d = Doc(load('table_store.h'))
    d.rep('#include <gyldan/radix_map/radix_map.h>\n',
          '#include <gyldan/radix_map/radix_map.h>\n#include <qwm_count.h>\n')
    d.rep('''        static_assert(!T::store_type.is_none(), "Copied objects require a nonzero named type");
''', '''        static_assert(!T::store_type.is_none(), "Copied objects require a nonzero named type");
        qwm::Timer qwm_timer(qwm::c.tbl_ns);
''')
    d.rep('''    template <class T> store::WriteLease<T, Self> write(ref<T> reference, transaction &tx) {
''', '''    template <class T> store::WriteLease<T, Self> write(ref<T> reference, transaction &tx) {
        qwm::Timer qwm_timer(qwm::c.tbl_ns);
''')
    return d.s


# ---------------------------------------------------------------- binding.h
def binding():
    d = Doc(load('binding.h'))
    d.rep('#include <gyldan/bplus_tree/types.h>\n',
          '#include <gyldan/bplus_tree/types.h>\n#include <qwm_count.h>\n')
    # Reader::get and Writer::View::get (read paths)
    d.rep('''            validate();
            return Directory::find(*view_, state_.directory, id).value_or(Ref{});''',
          '''            validate();
            ++qwm::c.ctx_get;
            return Directory::find(*view_, state_.directory, id).value_or(Ref{});''')
    d.rep('''                validate();
                return Directory::find(storage(), writer_->state_->directory, id).value_or(Ref{});''',
          '''                validate();
                ++qwm::c.ctx_get;
                return Directory::find(storage(), writer_->state_->directory, id).value_or(Ref{});''')
    d.rep('''            const auto at = pending_.find(id);
            if (at != pending_.end()) {
                return at->second;
            }
            return Directory::find''', '''            const auto at = pending_.find(id);
            if (at != pending_.end()) {
                ++qwm::c.mut_get_pending;
                return at->second;
            }
            ++qwm::c.mut_get_dir;
            return Directory::find''')
    d.rep('''        void set(SlotId id, Ref value) {
            ready();''', '''        void set(SlotId id, Ref value) {
            ready();
            ++qwm::c.mut_set;''')
    return d.s


# ---------------------------------------------------------------- radix_map.h
def radix(patch):
    d = Doc(load('radix_map.h'))
    d.rep('#include <gyldan/radix_map/detail/nodes.h>\n',
          '#include <gyldan/radix_map/detail/nodes.h>\n#include <bitset>\n#include <qwm_count.h>\n')
    d.rep('''    using Tx = typename S::transaction;

  public:''', '''    using Tx = typename S::transaction;
    static constexpr int qwm_family() noexcept {
        if constexpr (requires { typename S::base_store; }) {
            if constexpr (std::same_as<Value, typename S::template fixed_ref<std::byte>>) {
                return 0;
            } else {
                return 2;
            }
        } else {
            return 1;
        }
    }

  public:''')
    # counters: find / open / batch
    d.rep('''    static std::optional<Value> find(const View &view, const Root &root, Key key) {
        static_cast<void>(view.number());''', '''    static std::optional<Value> find(const View &view, const Root &root, Key key) {
        ++qwm::c.find[qwm_family()];
        static_cast<void>(view.number());''')
    d.rep('''    static const Node *open(const View &view, const NodeRef &at, Level level) {
        const auto bytes = at.read_bytes(view);''', '''    static const Node *open(const View &view, const NodeRef &at, Level level) {
        ++qwm::c.open[qwm_family()];
        const auto bytes = at.read_bytes(view);''')
    d.rep('''        Batch(Tx &tx, const Root &root) : tx_(&tx), root_(root) {
            static_cast<void>(tx.number());''', '''        Batch(Tx &tx, const Root &root) : tx_(&tx), root_(root) {
            ++qwm::c.batches[qwm_family()];
            static_cast<void>(tx.number());''')

    if not patch:
        d.rep('''            for (std::size_t slot = 0; slot < fanout; ++slot) {
                plan.children[slot] = node->children[slot].load(*tx_);
            }
            return branches_.emplace(key, std::move(plan)).first->second;''', '''            for (std::size_t slot = 0; slot < fanout; ++slot) {
                plan.children[slot] = node->children[slot].load(*tx_);
            }
            qwm::c.mirror_load[qwm_family()] += fanout;
            return branches_.emplace(key, std::move(plan)).first->second;''')
        d.rep('''        auto copy = fresh<Node>(tx, level);
        if constexpr (std::same_as<Node, Branch>) {''', '''        auto copy = fresh<Node>(tx, level);
        if constexpr (std::same_as<Node, Branch>) {
            ++qwm::c.copy_branch[qwm_family()];
            qwm::c.copy_field_ops[qwm_family()] += fanout;''')
        d.rep('''        } else {
            for (std::size_t slot = 0; slot < fanout; ++slot) {
                if (present(*source, slot)) {''', '''        } else {
            ++qwm::c.copy_leaf[qwm_family()];
            for (std::size_t slot = 0; slot < fanout; ++slot) {
                if (present(*source, slot)) {
                    ++qwm::c.copy_field_ops[qwm_family()];''')
        return d.s

    # ---- R1: lazy per-digit mirroring of Batch branch children
    d.rep('''        struct BranchPlan {
            store::Created<BranchRef, Branch, S> node;
            std::array<NodeRef, fanout> children{};
        };''', '''        struct BranchPlan {
            store::Created<BranchRef, Branch, S> node;
            std::array<NodeRef, fanout> children{};
            std::bitset<fanout> loaded{};
        };''')
    d.rep('''        std::map<BranchKey, BranchPlan> branches_;''',
          '''        mutable std::map<BranchKey, BranchPlan> branches_;''')
    d.rep('''            BranchPlan plan{writable<Branch>(*tx_, at, level)};
            const auto *node = plan.node.ref.read(*tx_);
            for (std::size_t slot = 0; slot < fanout; ++slot) {
                plan.children[slot] = node->children[slot].load(*tx_);
            }
            return branches_.emplace(key, std::move(plan)).first->second;
        }''', '''            BranchPlan plan{writable<Branch>(*tx_, at, level)};
            if (at.is_null()) {
                plan.loaded.set(); // a fresh branch has only null children
            }
            return branches_.emplace(key, std::move(plan)).first->second;
        }

        // Mirror one child on first use. The plan node is either this
        // transaction's own node or its fresh copy; neither changes before
        // commit, so a late load returns what the eager loop would have.
        NodeRef &child_of(BranchPlan &plan, std::size_t slot) const {
            if (!plan.loaded.test(slot)) {
                ++qwm::c.mirror_load[qwm_family()];
                plan.children[slot] = plan.node.ref.read(*tx_)->children[slot].load(*tx_);
                plan.loaded.set(slot);
            }
            return plan.children[slot];
        }''')
    d.rep('''            plan.children[slot] = std::move(child);
        }''', '''            plan.children[slot] = std::move(child);
            plan.loaded.set(slot);
        }''')
    d.rep('''            auto &plan = branch(level, at, key);
            auto child = path(level.below(), plan.children[slot], index, value, deleting);''',
          '''            auto &plan = branch(level, at, key);
            auto child = path(level.below(), child_of(plan, slot), index, value, deleting);''')
    d.rep('''                at = plan != branches_.end()
                         ? plan->second.children[slot]''', '''                at = plan != branches_.end()
                         ? child_of(plan->second, slot)''')
    # ---- R2: clone-then-restamp copy of a published node
    d.rep('''        auto copy = fresh<Node>(tx, level);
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
        return copy;''', '''        // Same allocation (type, size, alignment) as fresh(); field-wise
        // lawful clone copies the position-independent stored words, then the
        // creation stamp is the only header word that differs from the source.
        auto copy = Ref::copy(tx, *source);
        copy.object.slot(&Node::header)
            .member(&detail::Header::created)
            .store(detail::Word(base::NumberAccess::raw(tx.number())));
        if constexpr (std::same_as<Node, Branch>) {
            ++qwm::c.copy_branch[qwm_family()];
        } else {
            ++qwm::c.copy_leaf[qwm_family()];
        }
        return copy;''')
    return d.s


# ---------------------------------------------------------------- bplus_tree.h
def bplus(patch):
    d = Doc(load('bplus_tree.h'))
    d.rep('#include <gyldan/bplus_tree/nodes.h>\n',
          '#include <gyldan/bplus_tree/nodes.h>\n#include <qwm_count.h>\n')
    d.rep('''    static Image image(const Context &context, NodeRef ref, TreeId owner, std::uint64_t level) {
        Image result{ref, open(context, ref, owner, level)};''', '''    static Image image(const Context &context, NodeRef ref, TreeId owner, std::uint64_t level) {
        ++qwm::c.bpt_image;
        Image result{ref, open(context, ref, owner, level)};''')
    d.rep('''    static void set_if_changed(Mutation &operation, SlotId slot, Ref ref) {
        if''', '''    static void set_if_changed(Mutation &operation, SlotId slot, Ref ref) {
        ++qwm::c.bpt_compare_get;
        if''')
    d.rep('''        try {
            // Scope supplies tree identity while all reads go through the shared staged session.
            Scope scoped(operation, owner);''', '''        ++qwm::c.bpt_prepare;
        qwm::Timer qwm_timer(qwm::c.bpt_ns);
        try {
            // Scope supplies tree identity while all reads go through the shared staged session.
            Scope scoped(operation, owner);''')
    d.rep('''                                const Probe &probe) {
        try {
            Scope scoped(operation, owner);''', '''                                const Probe &probe) {
        ++qwm::c.bpt_erase;
        qwm::Timer qwm_timer(qwm::c.bpt_ns);
        try {
            Scope scoped(operation, owner);''')
    if not patch:
        return d.s

    # ---- baseline carried by an Image (only for the insert/assign path)
    d.rep('''        detail::Buffer<Ref> fences{};
        NodeRef next{};

        bool leaf() const noexcept {''', '''        detail::Buffer<Ref> fences{};
        NodeRef next{};
        // Slot contents as last read or written through this image. Only
        // tracked images (insert/assign path, fresh nodes) use the diff write.
        bool tracked = false;
        bool count_known = false;
        std::size_t base_count = 0;
        detail::Buffer<Ref> base_keys{};
        detail::Buffer<Ref> base_data{};
        Ref base_next{};

        bool leaf() const noexcept {''')
    # fresh nodes: every slot of a newly reserved range is absent
    d.rep('''        made.object.slot(&Node::domain).store(domain);
        return {made.ref, made.ref.read(operation.storage())};
    }''', '''        made.object.slot(&Node::domain).store(domain);
        Image result{made.ref, made.ref.read(operation.storage())};
        result.tracked = true; // fresh reservation: count absent, all positions absent
        return result;
    }

    static void track(Image &node) {
        node.tracked = true;
        node.count_known = true;
        node.base_count = node.count();
        node.base_next = node.next.template as<std::byte>();
        node.base_keys.clear();
        node.base_data.clear();
        if (node.leaf()) {
            for (const auto &entry : node.entries) {
                node.base_keys.push_back(entry.key);
                node.base_data.push_back(entry.value);
            }
        } else {
            node.base_keys = node.fences;
            for (const auto &child : node.children) {
                node.base_data.push_back(child.template as<std::byte>());
            }
        }
    }''')
    # ---- B3 diff write
    d.rep('''    static void write(Mutation &operation, const Image &node) {
        const auto &descriptor = *node.descriptor;''', '''    static void write(Mutation &operation, Image &node) {
        if (node.tracked) {
            write_diff(operation, node);
            return;
        }
        write_full(operation, node);
    }

    // Issues exactly the set() calls set_if_changed would issue, in the same
    // order, because the baseline equals the slot contents (positions at or
    // beyond the count are absent or null tombstones by construction).
    static void write_diff(Mutation &operation, Image &node) {
        const auto &descriptor = *node.descriptor;
        if (!node.count_known || node.base_count != node.count()) {
            operation.set(position(descriptor, 0),
                          B::capture(operation.storage(), detail::Word(node.count())));
        }
        const auto next = node.next.template as<std::byte>();
        if (next != node.base_next) {
            operation.set(position(descriptor, 1), next);
        }
        for (std::size_t i = 0; i < width; ++i) {
            const auto key = node.leaf() ? (i < node.entries.size() ? node.entries[i].key : Ref{})
                                         : (i < node.fences.size() ? node.fences[i] : Ref{});
            const auto data =
                node.leaf() ? (i < node.entries.size() ? node.entries[i].value : Ref{})
                            : (i < node.children.size() ? node.children[i].template as<std::byte>()
                                                        : Ref{});
            const auto old_key = i < node.base_keys.size() ? node.base_keys[i] : Ref{};
            const auto old_data = i < node.base_data.size() ? node.base_data[i] : Ref{};
            if (key != old_key) {
                operation.set(key_position(descriptor, i), key);
            }
            if (data != old_data) {
                operation.set(data_position(descriptor, i), data);
            }
        }
        track(node);
    }

    static void write_full(Mutation &operation, const Image &node) {
        const auto &descriptor = *node.descriptor;''')
    # merge() passes const right to retire only; left is non-const already. write(left) ok.
    # ---- B2 image-based lower
    d.rep('''    struct Split {
        NodeRef left;
        NodeRef right;
        Ref fence;
    };''', '''    template <class Context>
    static std::size_t lower_image(const Context &context, const Image &node, const Probe &probe,
                                   bool branch) {
        std::size_t first = 0;
        std::size_t count = branch ? node.fences.size() : node.entries.size();
        while (first < count) {
            const auto middle = first + (count - first) / 2;
            const auto &key = branch ? node.fences[middle] : node.entries[middle].key;
            const auto ordering = KeyPolicy::order(context, probe, key);
            if (ordering > 0 || (branch && ordering == 0)) {
                first = middle + 1;
            } else {
                count = middle;
            }
        }
        return first;
    }

    struct Split {
        NodeRef left;
        NodeRef right;
        Ref fence;
    };

    // Tail of insert_node for one level whose image already holds the change.
    static Split settle(Mutation &operation, TreeId owner, Image &node, std::uint64_t level) {
        if (node.count() <= (level == 0 ? leaf_capacity : branch_capacity)) {
            write(operation, node);
            return {node.ref, {}, {}};
        }
        auto right = create(operation, owner, level);
        const auto pivot = (node.count() + 1) / 2;
        Ref fence;
        if (level == 0) {
            right.entries.assign(node.entries.begin() + static_cast<std::ptrdiff_t>(pivot),
                                 node.entries.end());
            node.entries.resize(pivot);
            fence = right.entries.front().key;
            right.next = node.next;
            node.next = right.ref;
        } else {
            fence = node.fences[pivot - 1];
            right.children.assign(node.children.begin() + static_cast<std::ptrdiff_t>(pivot),
                                  node.children.end());
            right.fences.assign(node.fences.begin() + static_cast<std::ptrdiff_t>(pivot),
                                node.fences.end());
            node.children.resize(pivot);
            node.fences.resize(pivot - 1);
        }
        write(operation, node);
        write(operation, right);
        return {node.ref, right.ref, fence};
    }''')
    # ---- B1 path(): tracked images, image-based lower
    d.rep('''            auto node = image(operation, at, owner, level);
            if (node.children.empty()) {
                detail::damaged();
            }
            const auto index = lower(operation, *node.descriptor, node.fences.size(), probe, true);
            at = node.children[index];
            result.push_back({std::move(node), index});
            --level;
        }
        leaf = image(operation, at, owner, 0);
        return result;''', '''            auto node = image(operation, at, owner, level);
            if (node.children.empty()) {
                detail::damaged();
            }
            const auto index = track_path ? lower_image(operation, node, probe, true)
                                          : lower(operation, *node.descriptor,
                                                  node.fences.size(), probe, true);
            at = node.children[index];
            if (track_path) {
                track(node);
            }
            result.push_back({std::move(node), index});
            --level;
        }
        leaf = image(operation, at, owner, 0);
        if (track_path) {
            track(leaf);
        }
        return result;''')
    d.rep('''    static detail::Buffer<PathEntry> path(Mutation &operation, TreeId owner, const Root &root,
                                          const Probe &probe, Image &leaf) {''',
          '''    static detail::Buffer<PathEntry> path(Mutation &operation, TreeId owner, const Root &root,
                                          const Probe &probe, Image &leaf,
                                          bool track_path = false) {''')
    # ---- prepare_with: reuse the path
    d.rep('''            Image leaf{{}, nullptr};
            if (!root.is_empty()) {
                static_cast<void>(path(operation, owner, root, probe, leaf));
                const auto index =
                    lower(operation, *leaf.descriptor, leaf.entries.size(), probe, false);
                if (index < leaf.entries.size() &&''', '''            Image leaf{{}, nullptr};
            detail::Buffer<PathEntry> ancestors;
            std::size_t leaf_index = 0;
            if (!root.is_empty()) {
                ancestors = path(operation, owner, root, probe, leaf, true);
                const auto index = lower_image(operation, leaf, probe, false);
                leaf_index = index;
                if (index < leaf.entries.size() &&''')
    d.rep('''            const auto split =
                insert_node(operation, owner, root.top_, base::NumberAccess::raw(root.height_) - 1,
                            probe, key, held_value);''', '''            // Same order of reads, allocations and set() calls as insert_node:
            // leaf first, then each ancestor that receives a split. An
            // ancestor whose child did not split is unchanged; insert_node's
            // write() of it issued no set() and allocated nothing.
            leaf.entries.insert(leaf.entries.begin() + static_cast<std::ptrdiff_t>(leaf_index),
                                Entry{key, held_value});
            auto split = settle(operation, owner, leaf, 0);
            for (auto step = ancestors.rbegin(); step != ancestors.rend(); ++step) {
                if (split.right.is_null()) {
                    break;
                }
                auto &node = step->node;
                node.children.insert(node.children.begin() +
                                         static_cast<std::ptrdiff_t>(step->child + 1),
                                     split.right);
                node.fences.insert(node.fences.begin() + static_cast<std::ptrdiff_t>(step->child),
                                   split.fence);
                split = settle(operation, owner, node, node.descriptor->level.value());
            }''')
    return d.s


# ov_bonly / ov_ronly: ablations (B+ changes only; radix changes only)
for root, bpatch, rpatch in (('ov_base', False, False), ('ov_patch', True, True),
                             ('ov_bonly', True, False), ('ov_ronly', False, True)):
    write(root, 'gyldan/generations/allocation.h', allocation())
    write(root, 'gyldan/object_table/table_store.h', table_store())
    write(root, 'gyldan/bplus_tree/binding.h', binding())
    write(root, 'gyldan/radix_map/radix_map.h', radix(rpatch))
    write(root, 'gyldan/bplus_tree/bplus_tree.h', bplus(bpatch))
print('ok')
