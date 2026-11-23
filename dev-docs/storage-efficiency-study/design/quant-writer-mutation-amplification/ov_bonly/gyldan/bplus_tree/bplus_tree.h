#pragma once
#include <algorithm>
#include <optional>
#include <tuple>
#include <vector>
#include <gyldan/bplus_tree/fixed_keys.h>
#include <gyldan/bplus_tree/nodes.h>
#include <qwm_count.h>

namespace gyldan::bplus_tree {
template <class Binding, class KeyPolicy, class Value, class Capacity = StandardCapacity>
    requires store::HeldValue<Value, typename Binding::Store>
class BPlusTree {
  public:
    using B = Binding;
    using S = typename B::Store;
    static_assert(base::StoreObject<store::Held<S, Value>> && alignof(store::Held<S, Value>) <= 8);
    using Ref = typename B::Ref;
    using Node = detail::Node<S>;
    static_assert(base::StoreObject<Node> && std::is_standard_layout_v<Node> &&
                  std::is_trivially_destructible_v<Node>);
    using NodeRef = typename S::template fixed_ref<Node>;
    using Probe = typename KeyPolicy::Probe;
    using InsertKey = typename KeyPolicy::InsertKey;
    using ValueType = Value;
    using Key = typename KeyPolicy::View;
    using Mutation = typename B::Mutation;

  private:
    static constexpr auto leaf_capacity = base::NumberAccess::raw(Capacity::leaf);
    static constexpr auto branch_capacity = base::NumberAccess::raw(Capacity::branch);
    static constexpr auto width = std::max(leaf_capacity, branch_capacity);
    static_assert(leaf_capacity >= 2 && branch_capacity >= 3);
    static_assert(width <= (std::numeric_limits<std::uint64_t>::max() - 2) / 2);
    static constexpr auto positions = 2 + 2 * width;

    struct Entry {
        Ref key;
        Ref value;
    };

    struct Image {
        NodeRef ref;
        const Node *descriptor;
        detail::Buffer<Entry> entries{};
        detail::Buffer<NodeRef> children{};
        detail::Buffer<Ref> fences{};
        NodeRef next{};
        // Slot contents as last read or written through this image. Only
        // tracked images (insert/assign path, fresh nodes) use the diff write.
        bool tracked = false;
        bool count_known = false;
        std::size_t base_count = 0;
        detail::Buffer<Ref> base_keys{};
        detail::Buffer<Ref> base_data{};
        Ref base_next{};

        bool leaf() const noexcept {
            return descriptor->level.value() == 0;
        }

        std::size_t count() const noexcept {
            return leaf() ? entries.size() : children.size();
        }
    };

  public:
    class StoredRoot;

    class Root {
        friend class BPlusTree;
        friend class StoredRoot;
        NodeRef top_{};
        Height height_ = Height::of(0);
        EntryCount count_ = EntryCount::of(0);

        Root(NodeRef top, Height height, EntryCount count)
            : top_(std::move(top)), height_(height), count_(count) {}

      public:
        Root() = default;

        ~Root() {}

        bool is_empty() const noexcept {
            return top_.is_null();
        }

        Height height() const noexcept {
            return height_;
        }

        EntryCount size() const noexcept {
            return count_;
        }

        friend bool operator==(const Root &, const Root &) = default;
    };

    class StoredRoot {
        friend struct store::LayoutAccess;
        typename S::template stored_fixed_ref<Node> top_{};
        detail::Word height_{};
        detail::Word count_{};

        void clone_word(const StoredRoot &source) noexcept {
            store::LayoutAccess::clone_field(top_, source.top_);
            height_ = source.height_;
            count_ = source.count_;
        }

      public:
        StoredRoot() = default;
        StoredRoot(const StoredRoot &) = delete;
        StoredRoot &operator=(const StoredRoot &) = delete;

        template <class Context> Root load(const Context &context) const {
            Root result(top_.load(context.storage()), Height::of(height_.value()),
                        EntryCount::of(count_.value()));
            validate(context, result);
            return result;
        }

        struct Prepared {
            store::PreparedWrite<S, typename S::template stored_fixed_ref<Node>> top;
            store::PreparedWrite<S, detail::Word> height;
            store::PreparedWrite<S, detail::Word> count;

            void install() && noexcept {
                std::move(top).install();
                std::move(height).install();
                std::move(count).install();
            }
        };

        template <class Context>
        static Prepared prepare(const Context &context, store::FieldSlot<S, StoredRoot> field,
                                const Root &root) {
            validate(context, root);
            return {field.member(&StoredRoot::top_).prepare(root.top_),
                    field.member(&StoredRoot::height_)
                        .prepare(detail::Word(base::NumberAccess::raw(root.height_))),
                    field.member(&StoredRoot::count_)
                        .prepare(detail::Word(base::NumberAccess::raw(root.count_)))};
        }
    };

    struct Inserted {
        Root root;
        Insertion outcome;
    };

    struct Erased {
        Root root;
        Erasure outcome;
    };

    static Root empty() {
        return {};
    }

    static EntryCount size(const Root &root) noexcept {
        return root.size();
    }

  private:
    static SlotId position(const Node &node, std::uint64_t offset) {
        if (offset >= positions) {
            detail::damaged();
        }
        return SlotId::at(detail::checked_add(node.first.value(), offset));
    }

    static SlotId key_position(const Node &node, std::size_t index) {
        return position(node, 2 + index);
    }

    static SlotId data_position(const Node &node, std::size_t index) {
        return position(node, 2 + width + index);
    }

    template <class Context>
    static const Node *open(const Context &context, NodeRef ref, TreeId owner,
                            std::uint64_t level) {
        if (ref.is_null() || level > 63) {
            detail::damaged();
        }
        const auto *node = detail::checked_target([&] { return ref.read(context.storage()); });
        if (node->domain.load(context.storage()) != context.domain_reference()) {
            throw InvalidTreeUse(TreeFault::foreign_domain);
        }
        if (node->policy.value() != KeyPolicy::tag || node->level.value() != level ||
            node->leaf_capacity.value() != leaf_capacity ||
            node->branch_capacity.value() != branch_capacity ||
            node->value_size.value() != sizeof(store::Held<S, Value>) ||
            node->owner.value() != base::NumberAccess::raw(owner) || node->first.value() == 0 ||
            node->first.value() > std::numeric_limits<std::uint64_t>::max() - positions) {
            detail::damaged();
        }
        return node;
    }

    template <class Context>
    static std::size_t occupancy(const Context &context, const Node &node) {
        const auto count =
            B::template load<detail::Word>(context, context.get(position(node, 0))).value();
        if (count > (node.level.value() == 0 ? leaf_capacity : branch_capacity)) {
            detail::damaged();
        }
        return static_cast<std::size_t>(count);
    }

    template <class Context> static Ref required(const Context &context, SlotId slot) {
        auto value = context.get(slot);
        if (value.is_null()) {
            detail::damaged();
        }
        return value;
    }

    template <class Context> static void validate(const Context &context, const Root &root) {
        context.validate();
        const auto height = base::NumberAccess::raw(root.height_);
        const auto count = base::NumberAccess::raw(root.count_);
        if (root.is_empty()) {
            if (height != 0 || count != 0) {
                detail::damaged();
            }
        } else {
            if (height == 0 || height > 64 || count == 0) {
                detail::damaged();
            }
            const auto *node = open(context, root.top_, context.owner(), height - 1);
            const auto occupied = occupancy(context, *node);
            if (occupied == 0 || (height > 1 && occupied < 2)) {
                detail::damaged();
            }
            if ((height == 1 && occupied != count) || occupied > count) {
                detail::damaged();
            }
        }
    }

    template <class Context>
    static Image image(const Context &context, NodeRef ref, TreeId owner, std::uint64_t level) {
        ++qwm::c.bpt_image;
        Image result{ref, open(context, ref, owner, level)};
        const auto count = occupancy(context, *result.descriptor);
        if (level == 0) {
            result.next = context.get(position(*result.descriptor, 1)).template as<Node>();
            for (std::size_t i = 0; i < count; ++i) {
                result.entries.push_back({required(context, key_position(*result.descriptor, i)),
                                          required(context, data_position(*result.descriptor, i))});
            }
        } else {
            for (std::size_t i = 0; i < count; ++i) {
                result.children.push_back(
                    required(context, data_position(*result.descriptor, i)).template as<Node>());
                if (i != 0) {
                    result.fences.push_back(
                        required(context, key_position(*result.descriptor, i - 1)));
                }
            }
        }
        return result;
    }

    static Image create(Mutation &operation, TreeId owner, std::uint64_t level) {
        const auto domain = operation.ensure_domain();
        const auto first = operation.reserve(ReservationCount::of(positions));
        auto made = S::template fixed_ref<Node>::create(operation.storage(), [&](Node &node) {
            node.policy = KeyPolicy::tag;
            node.level = level;
            node.leaf_capacity = leaf_capacity;
            node.branch_capacity = branch_capacity;
            node.value_size = sizeof(store::Held<S, Value>);
            node.owner = base::NumberAccess::raw(owner);
            node.first = base::NumberAccess::raw(first);
        });
        made.object.slot(&Node::domain).store(domain);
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
    }

    static void set_if_changed(Mutation &operation, SlotId slot, Ref ref) {
        ++qwm::c.bpt_compare_get;
        if (operation.get(slot) != ref) {
            operation.set(slot, std::move(ref));
        }
    }

    static void write(Mutation &operation, Image &node) {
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
        const auto &descriptor = *node.descriptor;
        const auto old = operation.get(position(descriptor, 0));
        if (old.is_null() ||
            B::template load<detail::Word>(operation, old).value() != node.count()) {
            operation.set(position(descriptor, 0),
                          B::capture(operation.storage(), detail::Word(node.count())));
        }
        set_if_changed(operation, position(descriptor, 1), node.next.template as<std::byte>());
        for (std::size_t i = 0; i < width; ++i) {
            const auto key = node.leaf() ? (i < node.entries.size() ? node.entries[i].key : Ref{})
                                         : (i < node.fences.size() ? node.fences[i] : Ref{});
            const auto data =
                node.leaf() ? (i < node.entries.size() ? node.entries[i].value : Ref{})
                            : (i < node.children.size() ? node.children[i].template as<std::byte>()
                                                        : Ref{});
            set_if_changed(operation, key_position(descriptor, i), key);
            set_if_changed(operation, data_position(descriptor, i), data);
        }
    }

    static void retire(Mutation &operation, const Image &node) {
        for (std::uint64_t i = 0; i < positions; ++i) {
            set_if_changed(operation, position(*node.descriptor, i), Ref{});
        }
    }

    template <class Context>
    static std::size_t lower(const Context &context, const Node &node, std::size_t count,
                             const Probe &probe, bool branch) {
        std::size_t first = 0;
        while (first < count) {
            const auto middle = first + (count - first) / 2;
            const auto ordering =
                KeyPolicy::order(context, probe, required(context, key_position(node, middle)));
            if (ordering > 0 || (branch && ordering == 0)) {
                first = middle + 1;
            } else {
                count = middle;
            }
        }
        return first;
    }

    template <class Context>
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
    }

    static Split insert_node(Mutation &operation, TreeId owner, NodeRef at, std::uint64_t level,
                             const Probe &probe, Ref key, Ref value) {
        auto node = image(operation, at, owner, level);
        if (level == 0) {
            const auto index =
                lower(operation, *node.descriptor, node.entries.size(), probe, false);
            node.entries.insert(node.entries.begin() + static_cast<std::ptrdiff_t>(index),
                                Entry{key, value});
        } else {
            const auto index = lower(operation, *node.descriptor, node.fences.size(), probe, true);
            const auto child =
                insert_node(operation, owner, node.children[index], level - 1, probe, key, value);
            if (!child.right.is_null()) {
                node.children.insert(node.children.begin() + static_cast<std::ptrdiff_t>(index + 1),
                                     child.right);
                node.fences.insert(node.fences.begin() + static_cast<std::ptrdiff_t>(index),
                                   child.fence);
            }
        }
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
    }

    struct PathEntry {
        Image node;
        std::size_t child;
    };

    static detail::Buffer<PathEntry> path(Mutation &operation, TreeId owner, const Root &root,
                                          const Probe &probe, Image &leaf,
                                          bool track_path = false) {
        detail::Buffer<PathEntry> result;
        auto at = root.top_;
        auto level = base::NumberAccess::raw(root.height_) - 1;
        while (level != 0) {
            auto node = image(operation, at, owner, level);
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
        return result;
    }

    static void predecessor_link(Mutation &operation, TreeId owner,
                                 const detail::Buffer<PathEntry> &ancestors, NodeRef next) {
        for (auto step = ancestors.rbegin(); step != ancestors.rend(); ++step) {
            if (step->child == 0) {
                continue;
            }
            auto at = step->node.children[step->child - 1];
            auto level = step->node.descriptor->level.value() - 1;
            auto node = image(operation, at, owner, level);
            while (level != 0) {
                if (node.children.empty()) {
                    detail::damaged();
                }
                at = node.children.back();
                node = image(operation, at, owner, --level);
            }
            node.next = next;
            write(operation, node);
            return;
        }
    }

    static void remove_child(Image &parent, std::size_t index) {
        parent.children.erase(parent.children.begin() + static_cast<std::ptrdiff_t>(index));
        if (!parent.fences.empty()) {
            parent.fences.erase(parent.fences.begin() +
                                static_cast<std::ptrdiff_t>(index == 0 ? 0 : index - 1));
        }
    }

    static void merge(Mutation &operation, Image &left, const Image &right, Ref fence) {
        if (left.leaf()) {
            left.entries.insert(left.entries.end(), right.entries.begin(), right.entries.end());
            left.next = right.next;
        } else {
            left.fences.push_back(fence);
            left.fences.insert(left.fences.end(), right.fences.begin(), right.fences.end());
            left.children.insert(left.children.end(), right.children.begin(), right.children.end());
        }
        write(operation, left);
        retire(operation, right);
    }

  public:
    template <class Context> class Cursor {
        friend class BPlusTree;
        const Context *context_;
        NodeRef leaf_;
        std::size_t index_;
        std::uint64_t epoch_;
        std::uint64_t limit_;
        bool exact_;

        Cursor(const Context &context, NodeRef leaf, std::size_t index, std::uint64_t limit,
               bool exact = false)
            : context_(&context), leaf_(std::move(leaf)), index_(index), epoch_(context.epoch()),
              limit_(limit), exact_(exact) {}

        void check() const {
            context_->validate();
            if (context_->epoch() != epoch_) {
                throw InvalidTreeUse(TreeFault::invalidated);
            }
        }

        const Node *current() const {
            check();
            if (leaf_.is_null()) {
                throw InvalidTreeUse(TreeFault::at_end);
            }
            const auto *node = open(*context_, leaf_, context_->owner(), 0);
            if (index_ >= occupancy(*context_, *node)) {
                detail::damaged();
            }
            return node;
        }

      public:
        ~Cursor() {}

        bool at_end() const {
            check();
            return leaf_.is_null();
        }

        Key key() const {
            return KeyPolicy::view(*context_,
                                   required(*context_, key_position(*current(), index_)));
        }

        Value value() const {
            return B::template load<Value>(*context_,
                                           required(*context_, data_position(*current(), index_)));
        }

        Ref key_reference() const {
            return required(*context_, key_position(*current(), index_));
        }

        void next() {
            const auto *node = current();
            if (limit_ == 0) {
                detail::damaged();
            }
            --limit_;
            ++index_;
            if (index_ == occupancy(*context_, *node)) {
                leaf_ = context_->get(position(*node, 1)).template as<Node>();
                index_ = 0;
                if (!leaf_.is_null()) {
                    if (limit_ == 0 ||
                        occupancy(*context_, *open(*context_, leaf_, context_->owner(), 0)) == 0) {
                        detail::damaged();
                    }
                } else if (exact_ && limit_ != 0) {
                    detail::damaged();
                }
            }
        }
    };

    template <class Context>
    static Cursor<Context> lower_bound(const Context &context, const Root &root,
                                       const Probe &probe) {
        validate(context, root);
        if (root.is_empty()) {
            return Cursor<Context>(context, {}, 0, 0);
        }
        auto at = root.top_;
        auto level = base::NumberAccess::raw(root.height_) - 1;
        while (level != 0) {
            const auto *node = open(context, at, context.owner(), level);
            const auto count = occupancy(context, *node);
            if (count == 0) {
                detail::damaged();
            }
            const auto index = lower(context, *node, count - 1, probe, true);
            at = required(context, data_position(*node, index)).template as<Node>();
            --level;
        }
        const auto *node = open(context, at, context.owner(), 0);
        const auto count = occupancy(context, *node);
        if (count == 0) {
            detail::damaged();
        }
        auto index = lower(context, *node, count, probe, false);
        if (index == count) {
            at = context.get(position(*node, 1)).template as<Node>();
            index = 0;
        }
        return Cursor<Context>(context, at, index, base::NumberAccess::raw(root.count_));
    }

    template <class Context>
    static Cursor<Context> begin(const Context &context, const Root &root) {
        validate(context, root);
        auto at = root.top_;
        auto level = base::NumberAccess::raw(root.height_);
        while (level > 1) {
            const auto *node = open(context, at, context.owner(), level - 1);
            if (occupancy(context, *node) == 0) {
                detail::damaged();
            }
            at = required(context, data_position(*node, 0)).template as<Node>();
            --level;
        }
        return Cursor<Context>(context, at, 0, base::NumberAccess::raw(root.count_), true);
    }
    template <class Context>
    static auto begin(Context &&, const Root &)
        requires(!std::is_lvalue_reference_v<Context>)
    = delete;
    template <class Context>
    static auto lower_bound(Context &&, const Root &, const Probe &)
        requires(!std::is_lvalue_reference_v<Context>)
    = delete;

    template <class Context>
    static std::optional<Value> find(const Context &context, const Root &root, const Probe &probe) {
        const auto cursor = lower_bound(context, root, probe);
        if (!cursor.at_end() && KeyPolicy::order(context, probe, cursor.key_reference()) == 0) {
            return cursor.value();
        }
        return std::nullopt;
    }

    template <class Context, class Visit>
    static void for_each(const Context &context, const Root &root, Visit &&visit) {
        auto cursor = begin(context, root);
        while (!cursor.at_end()) {
            visit(cursor.key(), cursor.value());
            cursor.next();
        }
    }

    template <class Context> class NodeView {
        friend class BPlusTree;
        const Context *context_;
        NodeRef ref_;
        std::uint64_t level_;

        NodeView(const Context &context, NodeRef ref, std::uint64_t level)
            : context_(&context), ref_(ref), level_(level) {}

        const Node *descriptor() const {
            return open(*context_, ref_, context_->owner(), level_);
        }

      public:
        ~NodeView() {}

        NodeRef reference() const {
            return ref_;
        }

        Height level() const {
            return Height::of(level_);
        }

        EntryCount count() const {
            return EntryCount::of(occupancy(*context_, *descriptor()));
        }

        SlotId first_slot() const {
            return SlotId::at(descriptor()->first.value());
        }

        Key key(SlotPosition index) const {
            const auto i = base::NumberAccess::raw(index);
            const auto count = base::NumberAccess::raw(this->count());
            if (i >= count || (level_ != 0 && i + 1 >= count)) {
                detail::damaged();
            }
            return KeyPolicy::view(
                *context_,
                required(*context_, key_position(*descriptor(), static_cast<std::size_t>(i))));
        }

        NodeRef child(SlotPosition index) const {
            const auto i = base::NumberAccess::raw(index);
            if (level_ == 0 || i >= base::NumberAccess::raw(count())) {
                detail::damaged();
            }
            return required(*context_, data_position(*descriptor(), static_cast<std::size_t>(i)))
                .template as<Node>();
        }
    };

    template <class Context, class Visit>
    static void for_each_node(const Context &context, const Root &root, Visit &&visit) {
        validate(context, root);
        const auto walk = [&](auto &&self, NodeRef at, std::uint64_t level) -> void {
            NodeView<Context> view(context, at, level);
            if (level == 0) {
                visit(view);
                return;
            }
            const auto child_count = view.count();
            if (child_count == EntryCount::of(0)) {
                detail::damaged();
            }
            visit(view);
            for (std::uint64_t i = 0; i < base::NumberAccess::raw(child_count); ++i) {
                self(self, view.child(SlotPosition::of(i)), level - 1);
            }
        };
        if (!root.is_empty()) {
            walk(walk, root.top_, base::NumberAccess::raw(root.height_) - 1);
        }
    }

    template <class Context>
    static detail::Buffer<NodeView<Context>> path_to(const Context &context, const Root &root,
                                                     const Probe &probe) {
        validate(context, root);
        detail::Buffer<NodeView<Context>> result;
        if (root.is_empty()) {
            return result;
        }
        auto at = root.top_;
        auto level = base::NumberAccess::raw(root.height_) - 1;
        while (true) {
            const auto *node = open(context, at, context.owner(), level);
            result.push_back(NodeView<Context>(context, at, level));
            if (level == 0) {
                break;
            }
            const auto count = occupancy(context, *node);
            if (count == 0) {
                detail::damaged();
            }
            at = required(context,
                          data_position(*node, lower(context, *node, count - 1, probe, true)))
                     .template as<Node>();
            --level;
        }
        return result;
    }

    template <class Context>
    static auto path_to(Context &&, const Root &, const Probe &)
        requires(!std::is_lvalue_reference_v<Context>)
    = delete;

  private:
    template <class PrepareKey>
    static Inserted prepare_with(Mutation &operation, TreeId owner, const Root &root,
                                 const Probe &probe, PrepareKey &&new_key, const Value &value) {
        ++qwm::c.bpt_prepare;
        qwm::Timer qwm_timer(qwm::c.bpt_ns);
        try {
            // Scope supplies tree identity while all reads go through the shared staged session.
            Scope scoped(operation, owner);
            validate(scoped, root);
            Image leaf{{}, nullptr};
            detail::Buffer<PathEntry> ancestors;
            std::size_t leaf_index = 0;
            if (!root.is_empty()) {
                ancestors = path(operation, owner, root, probe, leaf, true);
                const auto index = lower_image(operation, leaf, probe, false);
                leaf_index = index;
                if (index < leaf.entries.size() &&
                    KeyPolicy::order(operation, probe, leaf.entries[index].key) == 0) {
                    leaf.entries[index].value = B::capture(operation.storage(), value);
                    operation.touch(owner);
                    write(operation, leaf);
                    return {root, Insertion::assigned};
                }
            }
            const auto count = detail::checked_add(base::NumberAccess::raw(root.count_), 1);
            const auto key = new_key();
            const auto held_value = B::capture(operation.storage(), value);
            operation.touch(owner);
            if (root.is_empty()) {
                auto first = create(operation, owner, 0);
                first.entries.push_back({key, held_value});
                write(operation, first);
                return {Root(first.ref, Height::of(1), EntryCount::of(1)), Insertion::inserted};
            }
            // Same order of reads, allocations and set() calls as insert_node:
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
            }
            if (split.right.is_null()) {
                return {Root(root.top_, root.height_, EntryCount::of(count)), Insertion::inserted};
            }
            auto top = create(operation, owner, base::NumberAccess::raw(root.height_));
            top.children = {split.left, split.right};
            top.fences = {split.fence};
            write(operation, top);
            return {Root(top.ref, Height::of(base::NumberAccess::raw(root.height_) + 1),
                         EntryCount::of(count)),
                    Insertion::inserted};
        } catch (...) {
            operation.fail();
            throw;
        }
    }

  public:
    static Inserted prepare_insert(Mutation &operation, TreeId owner, const Root &root,
                                   const InsertKey &input, const Value &value) {
        try {
            const auto &probe = KeyPolicy::probe(operation, input);
            return prepare_with(
                operation, owner, root, probe, [&] { return KeyPolicy::prepare(operation, input); },
                value);
        } catch (...) {
            operation.fail();
            throw;
        }
    }

    // Direct adoption is the nonrecursive pool admission path. Validate the
    // supplied allocation against the probe before admitting it to this policy.
    static Inserted prepare_insert_reference(Mutation &operation, TreeId owner, const Root &root,
                                             const Probe &probe, Ref key, const Value &value) {
        try {
            if (KeyPolicy::order(operation, probe, key) != 0) {
                detail::damaged();
            }
            return prepare_with(operation, owner, root, probe, [&] { return key; }, value);
        } catch (...) {
            operation.fail();
            throw;
        }
    }

    static Erased prepare_erase(Mutation &operation, TreeId owner, const Root &root,
                                const Probe &probe) {
        ++qwm::c.bpt_erase;
        qwm::Timer qwm_timer(qwm::c.bpt_ns);
        try {
            Scope scoped(operation, owner);
            validate(scoped, root);
            if (root.is_empty()) {
                return {root, Erasure::absent};
            }
            Image node{{}, nullptr};
            auto ancestors = path(operation, owner, root, probe, node);
            const auto index =
                lower(operation, *node.descriptor, node.entries.size(), probe, false);
            if (index == node.entries.size() ||
                KeyPolicy::order(operation, probe, node.entries[index].key) != 0) {
                return {root, Erasure::absent};
            }
            operation.touch(owner);
            node.entries.erase(node.entries.begin() + static_cast<std::ptrdiff_t>(index));
            if (node.entries.empty() && !ancestors.empty() &&
                ancestors.back().node.children.size() == 1) {
                predecessor_link(operation, owner, ancestors, node.next);
            }
            write(operation, node);
            while (!ancestors.empty()) {
                auto step = std::move(ancestors.back());
                ancestors.pop_back();
                auto &parent = step.node;
                auto child = step.child;
                if (node.count() == 0 && (!node.leaf() || parent.children.size() == 1)) {
                    retire(operation, node);
                    remove_child(parent, child);
                } else {
                    while (true) {
                        const auto capacity = node.leaf() ? leaf_capacity : branch_capacity;
                        if (child > 0) {
                            auto left = image(operation, parent.children[child - 1], owner,
                                              node.descriptor->level.value());
                            if (left.count() + node.count() <= capacity) {
                                merge(operation, left, node, parent.fences[child - 1]);
                                remove_child(parent, child);
                                --child;
                                node = std::move(left);
                                continue;
                            }
                        }
                        if (child + 1 < parent.children.size()) {
                            auto right = image(operation, parent.children[child + 1], owner,
                                               node.descriptor->level.value());
                            if (node.count() + right.count() <= capacity) {
                                merge(operation, node, right, parent.fences[child]);
                                remove_child(parent, child + 1);
                                continue;
                            }
                        }
                        break;
                    }
                }
                write(operation, parent);
                node = std::move(parent);
            }
            const auto count = base::NumberAccess::raw(root.count_) - 1;
            if (count == 0) {
                retire(operation, node);
                return {empty(), Erasure::erased};
            }
            auto height = base::NumberAccess::raw(root.height_);
            while (!node.leaf() && node.children.size() == 1) {
                const auto child = node.children.front();
                retire(operation, node);
                --height;
                node = image(operation, child, owner, height - 1);
            }
            return {Root(node.ref, Height::of(height), EntryCount::of(count)), Erasure::erased};
        } catch (...) {
            operation.fail();
            throw;
        }
    }

    static Insertion insert_or_assign(typename B::Writer &writer, TreeId owner, Root &root,
                                      const InsertKey &key, const Value &value) {
        Mutation operation(writer);
        const auto prepared = prepare_insert(operation, owner, root, key, value);
        std::move(operation).commit();
        root = prepared.root;
        return prepared.outcome;
    }

    static Erasure erase(typename B::Writer &writer, TreeId owner, Root &root, const Probe &key) {
        Mutation operation(writer);
        const auto prepared = prepare_erase(operation, owner, root, key);
        std::move(operation).commit();
        root = prepared.root;
        return prepared.outcome;
    }

  private:
    struct Scope {
        Mutation *operation;
        TreeId owner_;

        Scope(Mutation &op, TreeId owner) : operation(&op), owner_(owner) {}

        void validate() const {
            static_cast<void>(operation->storage().number());
        }

        auto &storage() const {
            return operation->storage();
        }

        TreeId owner() const {
            return owner_;
        }

        Ref get(SlotId id) const {
            return operation->get(id);
        }

        Ref domain_reference() const {
            return operation->domain_reference();
        }
    };

  public:
    static auto staged(Mutation &operation, TreeId owner) {
        return Scope(operation, owner);
    }
};
} // namespace gyldan::bplus_tree
