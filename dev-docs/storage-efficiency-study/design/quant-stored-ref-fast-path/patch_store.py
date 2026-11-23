"""Builds overlay/gyldan/generations/store.h from orig/store.h (QSR_A/QSR_B/QSR_C variants).

Scratch-only: the workspace header is never modified.
"""
import pathlib

here = pathlib.Path(__file__).parent
src = here / 'orig' / 'store.h'
dst = here / 'overlay' / 'gyldan' / 'generations' / 'store.h'
s = src.read_text(encoding='utf-8').replace('\r\n', '\n')


def rep(old, new, count=1):
    global s
    n = s.count(old)
    assert n == count, (old[:80], n)
    s = s.replace(old, new)


rep('#include <gyldan/store/reference.h>\n',
    '#include <gyldan/store/reference.h>\n#include <gyldan/qsr_count.h>\n')

rep('''template <DatabaseSpace Space = HeapSegments, WriterExclusion Lock = HeapLock,
          Checking Check = default_check>
class GenerationStore {''', '''namespace detail {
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
class GenerationStore {''')

rep('''        Self *owner_;
        Snapshot<Space, Check> snapshot_;
''', '''        Self *owner_;
        Snapshot<Space, Check> snapshot_;
#if QSR_C
        mutable detail::ViewCache cache_;
#endif
''')
rep('''        Self *owner_;
        typename WriterType::Commit commit_;
''', '''        Self *owner_;
        typename WriterType::Commit commit_;
#if QSR_C
        mutable detail::ViewCache cache_;
#endif
''')

rep('''    void visible(pointer<std::byte> location, byte_count size, AllocationMark mark) const {''', '''    // QSR overlay: header() against a view the caller already holds (same checks, same order).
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

    void visible(pointer<std::byte> location, byte_count size, AllocationMark mark) const {''')

rep('''    void own(const std::shared_ptr<Data> &data, pointer<std::byte> location) const {
        auto *metadata = header(location);''', '''    void own_in(const std::shared_ptr<Data> &data, pointer<std::byte> location,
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
        auto *metadata = header(location);''')

rep('''    template <class T, class View>
    auto resolve(fixed_ref<T> ref, const View &view, bool exact = true) const {
        static_assert(base::StoreObject<T>);
        check_owner(view);
        auto location = ref.location_.template as<std::byte>();
        if constexpr (Check == Checking::checked) {
            if (detail::PointerAccess::context(location) != space_.context_handle()) {
                throw store::InvalidReference(store::ReferenceFault::wrong_transaction);
            }
            visible(location, byte_count::bytes(1), mark_of(view));
        }
        auto *metadata = header(location);''', '''#if QSR_B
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
        auto *metadata = header(location);''')

rep('''            static_cast<void>(resolve(ref, view));
            return ref.location_.get();
        }
    }''', '''#if QSR_B
            const auto resolved = resolve_in(ref, view);
            return address_in(ref.location_, resolved.second);
#else
            static_cast<void>(resolve(ref, view));
            return ref.location_.get();
#endif
        }
    }''')

rep('''        static_cast<void>(resolve(ref, tx));
        if constexpr (Check == Checking::checked) {
            own(tx.commit_.context(), ref.location_.template as<std::byte>());
        }
        return store::LeaseAccess::object<T, Self>(
            {this, tx.commit_.context(), ref.location_.template as<std::byte>()},
            ref.location_.get());''', '''#if QSR_B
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
#endif''')

rep('''        auto *metadata = resolve(ref, view, false);
        return {ref.location_.get(), static_cast<std::size_t>(metadata->size.value())};''', '''#if QSR_B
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
#endif''')

rep('''        auto *metadata = resolve(ref, tx, false);
        if constexpr (Check == Checking::checked) {
            own(tx.commit_.context(), ref.location_);
        }
        return store::LeaseAccess::bytes<Self>(
            {this, tx.commit_.context(), ref.location_},
            {ref.location_.get(), static_cast<std::size_t>(metadata->size.value())});''', '''#if QSR_B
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
#endif''')

rep('''    template <class View>
    void validate_holder(const View &view, const void *field, byte_count size, bool writing) const {
        if constexpr (Check == Checking::checked) {
            check_owner(view);
            auto found = Space::locate(field);
            if (!found || found->space != space_.context_handle()) {
                throw store::InvalidReference(store::ReferenceFault::holder_not_own);
            }
            visible(detail::PointerAccess::make<std::byte, Space, Check>(
                        found->space, (std::uint64_t{detail::raw(found->segment)} << 48) |
                                          detail::raw(found->offset)),
                    size, mark_of(view));
            auto *metadata = Space::allocation_at(found->space, found->segment, found->offset);''', '''    template <class View>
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
#endif''')

rep('''            visible(target, byte_count::bytes(metadata->size.value()), mark_of(view));
            if (writing) {
                if constexpr (std::same_as<View, transaction>) {
                    view.commit_.context()->require_mutable();
                    own(view.commit_.context(), target);
                } else {
                    throw store::InvalidReference(store::ReferenceFault::holder_not_own);
                }
            }
        }
    }''', '''            visible(target, byte_count::bytes(metadata->size.value()), mark_of(view));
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
    }''')

rep('''    template <class View> auto load(const View &view) const {
        view.owner().validate_holder(view, this, base::ByteCount::of<StoredFixedRef>(), false);
        return FixedRef<T, S>(pointer_.locate());
    }''', '''    template <class View> auto load(const View &view) const {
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
    }''')

dst.write_text(s, encoding='utf-8', newline='\n')
print('wrote', dst)
