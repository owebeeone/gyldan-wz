#pragma once
#include <gyldan/generations/bootstrap.h>
#include <gyldan/generations/allocation_index.h>
#include <gyldan/mapped/address_table.h>
#include <gyldan/mapped/segment_protocol.h>
#include <gyldan/mapped/segment_certificate.h>
#include <functional>
#include <map>
#include <gyldan/qsr_count.h>

namespace gyldan::mapped {
template <class Traits> class FrozenReplay;
template <class Traits> class PhysicalRecovery;

template <class Folder = files::DiskFolders::folder, class Mapping = files::Mapping,
          class Reservation = files::Reservation, class Boot = files::SystemBoot,
          class Uuids = files::SystemUuidSource>
struct MappedTraits {
    using folder = Folder;
    using mapping = Mapping;
    using reservation = Reservation;
    using boot = Boot;
    using uuids = Uuids;
};

template <class Traits = MappedTraits<>> class SegmentFiles {
    friend class FrozenReplay<Traits>;
    friend class PhysicalRecovery<Traits>;
    using Folder = typename Traits::folder;
    using File = typename Folder::file;
    using Mapping = typename Traits::mapping;
    using Registry = detail::AddressTable<typename Traits::reservation>;
    using Catalog = catalog::Catalog<catalog::CatalogTraits<Folder>>;
    inline static const std::byte binding_tag_{};

  public:
    struct context;

    struct Located {
        context *space;
        SegmentNumber segment;
        base::ByteOffset offset;
    };

    struct FileBinding {
        files::FileName name;
        files::PhysicalFile physical;
        catalog::FileId file;
    };

  private:
    enum class JobPhase { none, prepared, queued, working, durable, protection_failed };

    struct Segment {
        File file;
        std::optional<Mapping> mapping;
        catalog::CommonHeader common;
        catalog::HeaderLayout layout;
        files::FileName name;
        files::PhysicalFile physical;
        detail::AddressRegistration registration;
        std::atomic<bool> admitted{false};
        std::atomic<bool> physically_mapped{true};
        std::atomic<bool> immutable{false};
        std::atomic<bool> logically_sealed{false};
        std::atomic<std::uint64_t> sealed_generation{0};
        // If both locks are needed, acquire context::cold first. The seal
        // worker releases this mutex before operating on files or mappings.
        mutable std::mutex seal_mutex;
        JobPhase job = JobPhase::none;
        std::optional<SealRecord> seal;
        std::optional<SealRecord> pending;
        std::optional<CheckpointOrigin> opened_origin;
        std::optional<CheckpointOrigin> sealing_origin;
        std::optional<CheckpointOrigin> pending_opened_origin;
        std::optional<CheckpointOrigin> pending_sealing_origin;
        generations::AllocationIndex allocations;

        Segment(context *state, File opened, Mapping mapped, catalog::CommonHeader header,
                catalog::HeaderLayout positions, files::FileName path, SegmentNumber number,
                std::uint64_t capacity, std::optional<SealRecord> closed)
            : file(std::move(opened)), mapping(std::move(mapped)), common(std::move(header)),
              layout(positions), name(std::move(path)), physical(file.physical()),
              registration{state,    &binding_tag_,
                           number,   mapping->base(),
                           capacity, closed ? detail::raw(closed->used_end) : capacity},
              seal(closed), allocations(base::ByteCount::bytes(capacity)) {
            immutable.store(closed.has_value(), std::memory_order_relaxed);
            logically_sealed.store(closed.has_value(), std::memory_order_relaxed);
            if (closed) {
                sealed_generation.store(detail::raw(closed->generation), std::memory_order_relaxed);
            }
        }

        ~Segment() {
            if (admitted.load(std::memory_order_relaxed)) {
                Registry::remove(registration);
            }
        }

        bool has_seal() const {
            std::lock_guard guard(seal_mutex);
            return seal.has_value();
        }
    };

  public:
    struct context {
        generations::SpaceIdentity identity = generations::SpaceIdentity::fresh();
        Folder folder;
        log::Channel logger;
        UnitSpec spec;
        Access access;
        typename Traits::boot boot;
        typename Traits::uuids uuids;
        std::array<std::atomic<Segment *>, 65536> slots{};
        std::array<std::atomic<std::byte *>, 65536> bases{};
        std::vector<std::unique_ptr<Segment>> owned;
        std::mutex cold;
        std::optional<catalog::CommonHeader> root_common;
        std::optional<catalog::HeaderLayout> root_layout;
        std::optional<File> root_file;
        std::optional<Mapping> root_mapping;
        std::unique_ptr<detail::AddressRegistration> root_registration;
        std::map<std::uint16_t, FileBinding> bindings;
        std::vector<Segment *> prepared;
        std::optional<AllocationMark> prepared_frontier;
        bool preparing = false;
        std::atomic<bool> quarantined{false};
        std::atomic<std::uint16_t> frontier{0};
        // QSR overlay (c): bumped by unmap; per-view segment-view caches revalidate on it.
        std::atomic<std::uint64_t> unmap_epoch{0};
        std::optional<ReplayAnchor> staged_anchor;
        std::optional<RootHead> pending_head;
        std::optional<generations::Checkpoint> begun_checkpoint;
        std::vector<Segment *> prepared_origins;
        detail::RootBytes<detail::head_bytes> pending_bytes{};
        bool activation_prepared = false;
        bool control_only = false;
        bool current_replay = false;
        std::function<void(SegmentNumber)> recovery_prepare;
        std::function<void(const generations::Checkpoint &, const generations::Checkpoint &,
                           std::span<const generations::UsedExtent>)>
            recovery_checkpoint;

        context(Folder source, UnitSpec settings, Access mode, typename Traits::boot boots,
                typename Traits::uuids ids)
            : folder(std::move(source)), spec(std::move(settings)), access(mode),
              boot(std::move(boots)), uuids(std::move(ids)) {
            folder = files::described_folder(
                std::move(folder), [unit = spec.naming.handle.unit](log::RecordBuilder &entry) {
                    entry.add("handle", unit.uuid().text());
                });
            logger = files::diagnostic_channel(folder, "mapped");
        }

        ~context() {
            if (root_registration) {
                Registry::remove(*root_registration);
            }
        }
    };

  private:
    std::shared_ptr<context> state_;

    explicit SegmentFiles(std::shared_ptr<context> state) : state_(std::move(state)) {}

    static catalog::CommonHeader header(context *s, bool root, SegmentNumber number) {
        const auto &handle = s->spec.naming.handle;
        return {root ? catalog::FileKind::root() : catalog::FileKind::segment(),
                {catalog::MajorVersion::of(2), catalog::MinorVersion::of(0)},
                catalog::CommonVersion::current(),
                handle.database,
                catalog::FileId::from_uuid(s->uuids.next()),
                handle.unit,
                root ? catalog::FileRole::unit_root : catalog::FileRole::unit_segment,
                root ? catalog::Coordinates::root(s->spec.set)
                     : catalog::Coordinates::segment(
                           s->spec.set, catalog::SegmentNumber::of(detail::raw(number))),
                handle.parents,
                {}};
    }

    static files::FileName name_for(context *s, bool root, SegmentNumber number) {
        // File UUID does not participate in canonical role/coordinate names.
        const auto &h = s->spec.naming.handle;
        catalog::CommonHeader common{
            root ? catalog::FileKind::root() : catalog::FileKind::segment(),
            {catalog::MajorVersion::of(1), catalog::MinorVersion::of(0)},
            catalog::CommonVersion::current(),
            h.database,
            catalog::FileId::from_uuid(h.unit.uuid()),
            h.unit,
            root ? catalog::FileRole::unit_root : catalog::FileRole::unit_segment,
            root ? catalog::Coordinates::root(s->spec.set)
                 : catalog::Coordinates::segment(s->spec.set,
                                                 catalog::SegmentNumber::of(detail::raw(number))),
            h.parents,
            {}};
        return files::FileName::from_native(
            std::string(catalog::name_of(s->spec.naming.stem, common).text()));
    }

    struct HeaderRead {
        catalog::CommonHeader common;
        catalog::HeaderLayout layout;
        base::Bytes kind;
    };

    static void refresh_bindings(context *s) {
        Catalog catalog(s->folder, kind_readers());
        const auto inventory = catalog.scan();
        std::map<std::uint16_t, FileBinding> bindings;
        if (const auto *database = inventory.database(s->spec.naming.handle.database)) {
            for (const auto &item : database->files()) {
                if (item.header.unit != s->spec.naming.handle.unit ||
                    item.header.coordinates.working_set() != s->spec.set ||
                    (item.header.role != catalog::FileRole::unit_root &&
                     item.header.role != catalog::FileRole::unit_segment)) {
                    continue;
                }
                std::uint16_t number = 0;
                if (item.header.role == catalog::FileRole::unit_segment) {
                    const auto coordinate = item.header.coordinates.segment_number();
                    if (!coordinate || detail::raw(*coordinate) == 0 ||
                        detail::raw(*coordinate) > 65535) {
                        throw DatabaseRefused(Refusal::wrong_number);
                    }
                    number = static_cast<std::uint16_t>(detail::raw(*coordinate));
                }
                auto found = bindings.find(number);
                if (found != bindings.end() && (found->second.physical != item.physical ||
                                                found->second.file != item.header.file)) {
                    throw DatabaseRefused(Refusal::wrong_number);
                }
                bindings.insert_or_assign(number,
                                          FileBinding{item.name, item.physical, item.header.file});
            }
        }
        s->bindings = std::move(bindings);
    }

    static files::FileName existing_name(context *s, bool root, SegmentNumber number) {
        if (!s->control_only) {
            refresh_bindings(s);
        }
        const auto found = s->bindings.find(detail::raw(number));
        return found == s->bindings.end() ? name_for(s, root, number) : found->second.name;
    }

    static HeaderRead read_header(context *s, File &file, bool root, SegmentNumber number) {
        auto bytes = file.read(base::ByteOffset::zero(), catalog::fixed_prefix_size());
        auto readers = kind_readers();
        auto prefix = catalog::probe_header(bytes, readers.registry());
        if (prefix.result.check != catalog::HeaderCheck::good) {
            if (prefix.result.check == catalog::HeaderCheck::not_ours) {
                throw DatabaseRefused(Refusal::not_segment, number);
            }
            if (prefix.result.check == catalog::HeaderCheck::unknown_kind) {
                throw DatabaseRefused(Refusal::other_kind, number);
            }
            if (prefix.result.check == catalog::HeaderCheck::unknown_major) {
                throw DatabaseRefused(Refusal::unsupported_format, number);
            }
            throw DatabaseRefused(Refusal::damaged, number);
        }
        bytes = file.read(base::ByteOffset::zero(), *prefix.required);
        auto decoded = catalog::read_header(bytes, readers.registry());
        if (decoded.check != catalog::HeaderCheck::good) {
            throw DatabaseRefused(Refusal::damaged, number);
        }
        auto common = *decoded.header;
        const auto &handle = s->spec.naming.handle;
        if (common.database != handle.database) {
            throw DatabaseRefused(Refusal::other_database, number);
        }
        if (common.unit != handle.unit || common.parents != handle.parents ||
            common.coordinates.working_set() != s->spec.set) {
            throw DatabaseRefused(Refusal::wrong_working_set, number);
        }
        if (common.kind != (root ? catalog::FileKind::root() : catalog::FileKind::segment()) ||
            common.role !=
                (root ? catalog::FileRole::unit_root : catalog::FileRole::unit_segment)) {
            throw DatabaseRefused(Refusal::other_kind, number);
        }
        if (!root && common.coordinates.segment_number() !=
                         catalog::SegmentNumber::of(detail::raw(number))) {
            throw DatabaseRefused(Refusal::wrong_number, number);
        }
        const auto layout = *decoded.layout;
        if (detail::raw(layout.body) > (root ? detail::root_first_object : detail::first_object)) {
            throw DatabaseRefused(Refusal::damaged, number);
        }
        return {
            std::move(common), layout,
            base::Bytes(bytes.begin() + static_cast<std::ptrdiff_t>(detail::raw(layout.kind.from)),
                        bytes.end())};
    }

    static auto word(context *s, std::size_t offset) noexcept {
        auto *bytes = s->root_mapping->base() + detail::raw(s->root_layout->kind.from) + offset;
        return std::atomic_ref<std::uint64_t>(*reinterpret_cast<std::uint64_t *>(bytes));
    }

    static void writable(context *s) {
        if (s->access == Access::reader) {
            throw DatabaseRefused(Refusal::read_only);
        }
        if (s->quarantined.load(std::memory_order_acquire)) {
            throw DatabaseRefused(Refusal::publication_quarantined);
        }
    }

    static void attach_root(context *s) {
        auto file = s->folder.open(existing_name(s, true, SegmentNumber::control()),
                                   {s->access == Access::reader ? files::FileAccess::read_only
                                                                : files::FileAccess::read_write});
        auto read = read_header(s, file, true, SegmentNumber::control());
        if (const auto found = s->bindings.find(0);
            found != s->bindings.end() &&
            (found->second.physical != file.physical() || found->second.file != read.common.file)) {
            throw DatabaseRefused(Refusal::damaged);
        }
        validate_root_header(read.kind, s->spec.tier, s->spec.capacity);
        const auto root = read_root_kind(read.common, read.kind);
        if (!s->control_only && root.standing() == Standing::replaced) {
            throw DatabaseRefused(Refusal::replaced);
        }
        if (detail::raw(read.layout.body) != detail::root_first_object ||
            detail::get(read.kind, 18, 2) != detail::raw(read.layout.kind.from) ||
            root.lineage().incarnation != s->spec.incarnation ||
            root.lineage().predecessor != s->spec.predecessor) {
            throw DatabaseRefused(Refusal::invalid_lineage);
        }
        if (file.length() != Mapping::unit()) {
            throw DatabaseRefused(Refusal::wrong_length);
        }
        auto mapping = Mapping::map(
            file, base::Alignment::bytes(detail::slice_bytes),
            s->access == Access::reader ? files::MappingAccess::read_only
                                        : files::MappingAccess::read_write,
            files::AddressLimit::below(reinterpret_cast<const void *>(detail::address_end)));
        s->root_common = std::move(read.common);
        s->root_layout = read.layout;
        s->root_file.emplace(std::move(file));
        s->root_mapping.emplace(std::move(mapping));
        if (!s->control_only &&
            word(s, detail::replaced_offset).load(std::memory_order_acquire) != 0) {
            throw DatabaseRefused(Refusal::replaced);
        }
        if (detail::get(read.kind, detail::ready_offset) > 1) {
            throw DatabaseRefused(Refusal::damaged);
        }
        s->root_registration = std::make_unique<detail::AddressRegistration>();
        s->root_registration->context = s;
        s->root_registration->binding = &binding_tag_;
        s->root_registration->number = SegmentNumber::control();
        s->root_registration->base = s->root_mapping->base();
        s->root_registration->capacity = detail::raw(Mapping::unit());
        s->root_registration->end.store(detail::raw(Mapping::unit()), std::memory_order_relaxed);
        Registry::install(*s->root_registration);
        s->bases[0].store(s->root_mapping->base(), std::memory_order_release);
    }

    static Segment &attach_locked(context *s, SegmentNumber number) {
        auto *existing = s->slots[detail::raw(number)].load(std::memory_order_acquire);
        if (existing && existing->mapping) {
            return *existing;
        }
        auto name = existing_name(s, false, number);
        auto inspected = s->folder.open(name, {files::FileAccess::read_only});
        auto read = read_header(s, inspected, false, number);
        auto kind = read_segment_header(read.kind);
        if (kind.number != number) {
            throw DatabaseRefused(Refusal::wrong_number, number);
        }
        if (kind.tier != s->spec.tier || kind.capacity != s->spec.capacity) {
            throw DatabaseRefused(Refusal::damaged, number);
        }
        if (inspected.length() != kind.capacity.bytes()) {
            throw DatabaseRefused(Refusal::wrong_length, number);
        }
        const bool immutable = kind.seal.has_value() ||
                               detail::raw(number) < s->frontier.load(std::memory_order_acquire);
        const bool can_write = s->access != Access::reader && !immutable;
        const auto physical = inspected.physical();
        if (const auto found = s->bindings.find(detail::raw(number));
            found != s->bindings.end() &&
            (found->second.physical != physical || found->second.file != read.common.file)) {
            throw DatabaseRefused(Refusal::damaged, number);
        }
        if (existing &&
            (existing->physical != physical || existing->common.file != read.common.file)) {
            throw DatabaseRefused(Refusal::wrong_number, number);
        }
        auto file = can_write ? s->folder.open(name, {files::FileAccess::read_write})
                              : std::move(inspected);
        if (file.physical() != physical) {
            throw DatabaseRefused(Refusal::damaged, number);
        }
        auto mapping = Mapping::map(
            file, base::Alignment::bytes(detail::slice_bytes),
            can_write ? files::MappingAccess::read_write : files::MappingAccess::read_only,
            files::AddressLimit::below(reinterpret_cast<const void *>(detail::address_end)));
        if (existing) {
            existing->file = std::move(file);
            existing->mapping.emplace(std::move(mapping));
            existing->physically_mapped.store(true, std::memory_order_release);
            existing->registration.base = existing->mapping->base();
            {
                std::lock_guard seal_guard(existing->seal_mutex);
                existing->seal = kind.seal;
            }
            if (kind.seal) {
                existing->sealed_generation.store(detail::raw(kind.seal->generation),
                                                  std::memory_order_release);
            }
            existing->registration.end.store(kind.seal ? detail::raw(kind.seal->used_end)
                                                       : detail::raw(kind.capacity),
                                             std::memory_order_release);
            return *existing;
        }
        auto segment = std::make_unique<Segment>(
            s, std::move(file), std::move(mapping), std::move(read.common), read.layout,
            std::move(name), number, detail::raw(kind.capacity), kind.seal);
        segment->immutable.store(immutable, std::memory_order_relaxed);
        segment->logically_sealed.store(immutable, std::memory_order_relaxed);
        auto *result = segment.get();
        s->owned.push_back(std::move(segment));
        s->slots[detail::raw(number)].store(result, std::memory_order_release);
        return *result;
    }

    static void admit(Segment &segment) {
        if (segment.admitted.load(std::memory_order_acquire)) {
            return;
        }
        auto fresh_seal =
            read_seal(segment.file.read(segment.layout.kind.from +
                                            base::ByteCount::bytes(detail::seal_offset),
                                        base::ByteCount::bytes(detail::seal_bytes)),
                      SegmentSize::of(base::ByteCount::bytes(segment.registration.capacity)));
        if (fresh_seal) {
            segment.mapping->make_read_only();
            std::lock_guard seal_guard(segment.seal_mutex);
            segment.seal = fresh_seal;
            segment.immutable.store(true, std::memory_order_release);
            segment.logically_sealed.store(true, std::memory_order_release);
            segment.sealed_generation.store(detail::raw(fresh_seal->generation),
                                            std::memory_order_release);
            segment.registration.end.store(detail::raw(fresh_seal->used_end),
                                           std::memory_order_release);
        }
        std::optional<SealRecord> seal;
        {
            std::lock_guard seal_guard(segment.seal_mutex);
            seal = segment.seal;
        }
        if (seal) {
            const auto count = detail::raw(seal->used_end) - detail::first_object;
            auto bytes = base::ByteView(reinterpret_cast<const std::uint8_t *>(
                                            segment.mapping->base() + detail::first_object),
                                        static_cast<std::size_t>(count));
            if (base::Crc32c::of(bytes) != seal->checksum) {
                throw DatabaseRefused(Refusal::damaged, segment.registration.number);
            }
        }
        Registry::install(segment.registration);
        segment.admitted.store(true, std::memory_order_release);
        auto *owner = static_cast<context *>(segment.registration.context);
        owner->bases[detail::raw(segment.registration.number)].store(segment.mapping->base(),
                                                                     std::memory_order_release);
    }

    [[noreturn]] static void cleanup_created(context *s, const files::FileName &name,
                                             files::PhysicalFile identity,
                                             std::exception_ptr primary) {
        std::vector<files::IoFailure> failures;
        auto subject = files::IoSubject::file(name.native());
        try {
            if (s->folder.physical(name) == identity) {
                s->folder.remove(name);
                s->folder.sync();
            } else {
                failures.emplace_back(files::IoFault::remove,
                                      std::make_error_code(std::errc::state_not_recoverable),
                                      subject);
            }
        } catch (const files::NotFound &) { /* The owned name is already absent. */
        } catch (const files::IoError &error) {
            failures.push_back(error.failure());
        }
        files::EntryObservation final;
        try {
            final = {files::EntryPresence::present, files::EntryDurability::unknown,
                     s->folder.physical(name)};
        } catch (const files::NotFound &) {
            final = {files::EntryPresence::absent, files::EntryDurability::unknown, {}};
        } catch (const files::IoError &error) {
            failures.push_back(error.failure());
        }
        throw files::CreationFailed(
            primary, std::move(failures),
            {std::move(subject),
             identity,
             {files::EntryPresence::absent, files::EntryDurability::unknown, {}},
             final});
    }

  public:
    static_assert(detail::raw(SegmentSize::unit()) % detail::raw(Mapping::unit()) == 0);
    static_assert(std::atomic_ref<std::uint64_t>::is_always_lock_free);
    static constexpr bool sealing_supported = true;

    static SegmentFiles create_unit(Folder folder, UnitSpec spec, typename Traits::boot boot = {},
                                    typename Traits::uuids uuids = {}) {
        auto s = std::make_shared<context>(std::move(folder), std::move(spec), Access::writer,
                                           std::move(boot), std::move(uuids));
        Catalog catalog(s->folder, kind_readers());
        auto common = header(s.get(), true, SegmentNumber::control());
        if ((s->spec.incarnation == Incarnation::first()) != !s->spec.predecessor ||
            (s->spec.predecessor && s->spec.initial_availability != Availability::rebuilding)) {
            throw DatabaseRefused(Refusal::invalid_lineage);
        }
        auto readers = kind_readers();
        const auto placeholder =
            base::Bytes(detail::root_first_object - detail::root_common_limit, 0);
        const auto common_size = static_cast<std::size_t>(detail::raw(
            catalog::encode_header(common, placeholder, readers.registry()).layout.kind.from));
        if (common_size > detail::root_common_limit) {
            throw DatabaseRefused(Refusal::unsupported_format);
        }
        auto kind = encode_root_header(s->spec.tier, s->spec.capacity, common_size);
        kind.resize(static_cast<std::size_t>(detail::root_first_object) - common_size, 0);
        if (s->spec.initial_availability == Availability::rebuilding) {
            detail::put(kind, detail::ready_offset, 0);
            s->access = Access::rebuilding;
        }
        alignas(8) std::array<std::byte, detail::root_first_object +
                                             sizeof(generations::AllocationMetadata) +
                                             sizeof(generations::GenerationDescriptor)>
            image{};
        std::array<std::byte, 8> publication{};
        generations::initialize_database_image<SegmentFiles>(
            image, publication, base::ByteOffset::at(detail::root_first_object));
        std::array<std::uint8_t, 8> address{};
        std::memcpy(address.data(), publication.data(), 8);
        const RootHead first{HeadSequence::first(),
                             generations::PublicationAddress::from_bytes(address),
                             GenerationNumber::first(),
                             {}};
        const auto head_bytes = detail::encode_head(first, common.file);
        std::copy(head_bytes.begin(), head_bytes.end(),
                  kind.begin() +
                      static_cast<std::ptrdiff_t>(detail::head_offsets[0] - common_size));
        RootLineage lineage;
        lineage.incarnation = s->spec.incarnation;
        lineage.predecessor = s->spec.predecessor;
        if (s->spec.initial_availability == Availability::ready) {
            lineage.phase = RootPhase::active;
            lineage.intent = first;
        }
        const auto lineage_bytes = detail::encode_lineage(lineage, detail::root_identity(common));
        std::copy(lineage_bytes.begin(), lineage_bytes.end(),
                  kind.begin() +
                      static_cast<std::ptrdiff_t>(detail::lineage_offsets[0] - common_size));
        std::optional<files::PhysicalFile> created_identity;
        auto created =
            catalog.create_file(s->spec.naming, common, kind, [&](File &file, const auto &) {
                file.allocate(Mapping::unit());
                file.write_at(base::ByteOffset::at(detail::root_first_object),
                              base::ByteView(reinterpret_cast<const std::uint8_t *>(
                                                 image.data() + detail::root_first_object),
                                             image.size() - detail::root_first_object));
                created_identity = file.physical();
            });
        if (created.outcome != files::Creation::created) {
            throw DatabaseRefused(Refusal::already_there);
        }
        try {
            attach_root(s.get());
        } catch (...) {
            auto primary = std::current_exception();
            if (s->root_registration) {
                Registry::remove(*s->root_registration);
                s->root_registration.reset();
            }
            s->root_mapping.reset();
            s->root_file.reset();
            cleanup_created(s.get(), created.name, *created_identity, primary);
        }
        return SegmentFiles(std::move(s));
    }

    // The caller selects the active set from Shared's activation metadata.
    // Candidate opens are explicitly rebuilding and cannot be offered as current.
    static SegmentFiles open(Folder folder, UnitSpec spec, Access access = Access::reader,
                             typename Traits::boot boot = {}, typename Traits::uuids uuids = {}) {
        auto s = std::make_shared<context>(std::move(folder), std::move(spec), access,
                                           std::move(boot), std::move(uuids));
        try {
            attach_root(s.get());
        } catch (const files::NotFound &) {
            throw DatabaseRefused(Refusal::missing);
        }
        if (access != Access::rebuilding) {
            check_current(s.get());
        }
        SegmentFiles result(s);
        std::optional<AllocationMark> writer_mark;
        if (access == Access::writer && result.trust() == Trust::trusted) {
            // Observe the published boundary under writer authority before
            // attachment. A seal worker can protect any older segment.
            writer_mark = generations::Snapshot<SegmentFiles>::latest(result).allocation_mark();
        }
        Catalog catalog(s->folder, kind_readers());
        auto inventory = catalog.scan();
        if (const auto *database = inventory.database(s->spec.naming.handle.database)) {
            for (const auto &item : database->files()) {
                if (item.header.unit != s->spec.naming.handle.unit ||
                    item.header.role != catalog::FileRole::unit_segment ||
                    item.header.coordinates.working_set() != s->spec.set) {
                    continue;
                }
                const auto number = item.header.coordinates.segment_number();
                if (!number || detail::raw(*number) == 0 || detail::raw(*number) > 65535) {
                    throw DatabaseRefused(Refusal::wrong_number);
                }
                attach_locked(s.get(),
                              SegmentNumber::at(static_cast<std::uint16_t>(detail::raw(*number))));
            }
        }
        if (access != Access::rebuilding) {
            check_current(s.get());
        }
        if (writer_mark) {
            result.refresh_seals(*writer_mark);
        } else if (access == Access::reader && result.trust() == Trust::trusted) {
            static_cast<void>(generations::Snapshot<SegmentFiles>::latest(result));
        }
        return result;
    }

    static SegmentFiles open_control(Folder folder, UnitSpec spec,
                                     const catalog::KnownFile &observed,
                                     Access access = Access::rebuilding,
                                     typename Traits::boot boot = {},
                                     typename Traits::uuids uuids = {}) {
        if (access != Access::rebuilding) {
            throw DatabaseRefused(Refusal::control_only);
        }
        auto s = std::make_shared<context>(std::move(folder), std::move(spec), access,
                                           std::move(boot), std::move(uuids));
        {
            auto file = s->folder.open(observed.name, {files::FileAccess::read_only});
            const auto root = inspect_root<Mapping>(file, observed);
            if (root.identity().database != s->spec.naming.handle.database ||
                root.identity().unit != s->spec.naming.handle.unit ||
                root.identity().set != s->spec.set ||
                root.lineage().incarnation != s->spec.incarnation ||
                root.lineage().predecessor != s->spec.predecessor) {
                throw DatabaseRefused(Refusal::invalid_lineage);
            }
        }
        s->control_only = true;
        s->bindings.emplace(std::uint16_t{0},
                            FileBinding{observed.name, observed.physical, observed.header.file});
        attach_root(s.get());
        return SegmentFiles(std::move(s));
    }

    std::shared_ptr<context> pin() const noexcept {
        return state_;
    }

    context *context_handle() const noexcept {
        return state_.get();
    }

    static generations::SpaceIdentity identity(context *s) noexcept {
        return s->identity;
    }

    static SegmentSize capacity(context *s) noexcept {
        return s->spec.capacity;
    }

    static RootHead current_head(context *s) {
        return detail::load_live_head(
            s->root_mapping->base(), s->root_common->file,
            static_cast<std::size_t>(detail::raw(s->root_layout->kind.from)) +
                detail::publication_offset);
    }

    class Publication {
        context *state_;

      public:
        explicit Publication(context *state) noexcept : state_(state) {}

        std::uint64_t load(std::memory_order = std::memory_order_seq_cst) const {
            const auto head = current_head(state_);
            std::uint64_t word_value;
            std::memcpy(&word_value, head.address.bytes().data(), 8);
            return word_value;
        }

        void store(std::uint64_t value,
                   std::memory_order = std::memory_order_seq_cst) const noexcept {
            auto *s = state_;
            std::uint64_t expected = 0;
            if (s->pending_head) {
                std::memcpy(&expected, s->pending_head->address.bytes().data(), 8);
            }
            if (!s->pending_head || expected != value) {
                std::terminate();
            }
            const auto slot = detail::head_offsets[detail::head_index(s->pending_head->sequence)];
            detail::store_head_words(s->root_mapping->base() + slot, s->pending_bytes);
            word(s, detail::publication_offset)
                .store(generations::detail::wire(detail::raw(s->pending_head->sequence)),
                       std::memory_order_release);
        }
    };

    static Publication publication(context *s) noexcept {
        return Publication(s);
    }

    void stage_replay_anchor(std::optional<ReplayAnchor> anchor) {
        auto *s = state_.get();
        writable(s);
        if (s->pending_head || s->activation_prepared) {
            throw DatabaseRefused(Refusal::activation_changed);
        }
        s->staged_anchor = std::move(anchor);
    }

    static void prepare_head(context *s, generations::PublicationAddress address,
                             GenerationNumber generation) {
        writable(s);
        if (s->activation_prepared) {
            throw DatabaseRefused(Refusal::activation_changed);
        }
        if (s->pending_head) {
            if (s->pending_head->address != address || s->pending_head->generation != generation) {
                throw DatabaseRefused(Refusal::activation_changed);
            }
            return;
        }
        const RootHead next{current_head(s).sequence.next(), address, generation, s->staged_anchor};
        s->pending_bytes = detail::encode_head(next, s->root_common->file);
        s->pending_head = next;
    }

    static void observe_snapshot(context *s, AllocationMark mark) noexcept {
        auto old = s->frontier.load(std::memory_order_relaxed);
        const auto next = detail::raw(mark.segment());
        while (old < next && !s->frontier.compare_exchange_weak(
                                 old, next, std::memory_order_release, std::memory_order_relaxed)) {
        }
    }

    static void check_current(context *s) {
        if (s->control_only) {
            throw DatabaseRefused(Refusal::control_only);
        }
        if (word(s, detail::replaced_offset).load(std::memory_order_acquire) != 0) {
            throw DatabaseRefused(Refusal::replaced);
        }
        const auto readiness = generations::detail::wire(
            word(s, detail::ready_offset).load(std::memory_order_acquire));
        if (readiness > 1) {
            throw DatabaseRefused(Refusal::damaged);
        }
        if (readiness != 1 && s->access != Access::rebuilding) {
            throw DatabaseRefused(Refusal::rebuilding);
        }
    }

    static void check_writer_current(context *s) {
        if (s->activation_prepared) {
            throw DatabaseRefused(Refusal::activation_changed);
        }
        if (!s->current_replay) {
            check_current(s);
            return;
        }
        if (s->control_only) {
            throw DatabaseRefused(Refusal::control_only);
        }
        if (word(s, detail::replaced_offset).load(std::memory_order_acquire) != 0) {
            throw DatabaseRefused(Refusal::replaced);
        }
    }

    template <generations::Checking Check>
    static generations::Snapshot<SegmentFiles, Check> writer_snapshot(const SegmentFiles &space) {
        auto *s = space.context_handle();
        check_writer_current(s);
        if (!s->current_replay) {
            return generations::Snapshot<SegmentFiles, Check>::latest(space);
        }
        auto result = generations::Snapshot<SegmentFiles, Check>::candidate(space);
        check_writer_current(s);
        return result;
    }

    MappingState state(SegmentNumber number) const noexcept {
        if (number == SegmentNumber::control()) {
            return MappingState::mapped;
        }
        auto *segment = state_->slots[detail::raw(number)].load(std::memory_order_acquire);
        return segment && segment->physically_mapped.load(std::memory_order_acquire)
                   ? MappingState::mapped
                   : MappingState::not_mapped;
    }

    static generations::SegmentView view(context *s, SegmentNumber number) {
        if (number == SegmentNumber::control()) {
            QSR_INC(view_control);
            return generations::SegmentView::whole(s->root_mapping->base(),
                                                   SegmentSize::of(Mapping::unit()))
                .body_start(base::ByteOffset::at(detail::root_first_object))
                .metadata(number, s->spec.tier, SegmentSize::of(Mapping::unit()));
        }
        QSR_INC(view_calls);
        if (s->control_only) {
            throw DatabaseRefused(Refusal::control_only, number);
        }
        auto *segment = s->slots[detail::raw(number)].load(std::memory_order_acquire);
        if (!segment || !segment->admitted.load(std::memory_order_acquire)) {
            std::lock_guard guard(s->cold);
            try {
                segment = &attach_locked(s, number);
                admit(*segment);
            } catch (const files::NotFound &) {
                if (word(s, detail::replaced_offset).load(std::memory_order_acquire) != 0) {
                    throw DatabaseRefused(Refusal::replaced, number);
                }
                throw DatabaseRefused(Refusal::missing, number);
            } catch (...) {
                if (word(s, detail::replaced_offset).load(std::memory_order_acquire) != 0) {
                    throw DatabaseRefused(Refusal::replaced, number);
                }
                throw;
            }
        }
        const auto sealed_generation = segment->sealed_generation.load(std::memory_order_acquire);
        const auto logical = segment->logically_sealed.load(std::memory_order_acquire) ||
                             detail::raw(number) < s->frontier.load(std::memory_order_acquire);
        return generations::SegmentView::bounded(
#if QSR_C
                   segment->registration.base,
#else
                   segment->mapping->base(),
#endif
                   base::ByteOffset::at(segment->registration.end.load(std::memory_order_acquire)))
            .metadata(
                number, s->spec.tier, s->spec.capacity,
                logical ? generations::Sealing::sealed : generations::Sealing::unsealed,
                logical && sealed_generation
                    ? std::optional(base::NumberAccess::make<GenerationNumber>(sealed_generation))
                    : std::nullopt);
    }

    auto view(SegmentNumber number) const {
        return view(state_.get(), number);
    }

    static std::byte *address(context *s, SegmentNumber number, base::ByteOffset offset) {
        auto *base = s->bases[detail::raw(number)].load(std::memory_order_acquire);
        if (!base) {
            base = view(s, number).base();
        }
        return base + detail::raw(offset);
    }

    catalog::DatabaseId database() const noexcept {
        return state_->spec.naming.handle.database;
    }

    catalog::UnitId unit() const noexcept {
        return state_->spec.naming.handle.unit;
    }

    Standing standing() const noexcept {
        return word(state_.get(), detail::replaced_offset).load(std::memory_order_acquire) == 0
                   ? Standing::current
                   : Standing::replaced;
    }

    // Caller guarantees quiescence of users of this segment's memory.
    void unmap(SegmentNumber number) {
        if (number == SegmentNumber::control()) {
            throw DatabaseRefused(Refusal::not_segment, number);
        }
        auto *s = state_.get();
        if (s->activation_prepared) {
            throw DatabaseRefused(Refusal::activation_changed);
        }
        std::lock_guard guard(s->cold);
        auto *segment = s->slots[detail::raw(number)].load(std::memory_order_acquire);
        if (!segment || !segment->mapping) {
            return;
        }
        s->bases[detail::raw(number)].store(nullptr, std::memory_order_release);
        s->unmap_epoch.fetch_add(1, std::memory_order_acq_rel);
        if (segment->admitted.exchange(false, std::memory_order_acq_rel)) {
            Registry::remove(segment->registration);
        }
        segment->mapping.reset();
        segment->physically_mapped.store(false, std::memory_order_release);
        segment->allocations.clear();
    }

    generations::SegmentView create_segment(SegmentNumber number, base::ByteCount size) {
        if (!SegmentSize::allows(size) || SegmentSize::of(size) != state_->spec.capacity) {
            throw generations::SegmentRefused(generations::SegmentRefusal::invalid_size);
        }
        try {
            if (view(number).is_known()) {
                throw generations::SegmentRefused(generations::SegmentRefusal::number_taken);
            }
        } catch (const DatabaseRefused &error) {
            if (error.reason() != Refusal::missing) {
                throw;
            }
        }
        prepare_segment(number);
        return view(number);
    }

    static std::optional<Located> locate(const void *address) noexcept {
        QSR_INC(locate_calls);
        auto *found = Registry::find(address);
        if (!found || found->binding != &binding_tag_) {
            return {};
        }
        return Located{static_cast<context *>(found->context), found->number,
                       base::ByteOffset::at(reinterpret_cast<std::uintptr_t>(address) -
                                            reinterpret_cast<std::uintptr_t>(found->base))};
    }

    // Real creation is preparation, outside admitted mutation/publication.
    void prepare_segment(SegmentNumber number) {
        auto *s = state_.get();
        writable(s);
        if (s->activation_prepared) {
            throw DatabaseRefused(Refusal::activation_changed);
        }
        check_writer_current(s);
        if (s->recovery_prepare) {
            s->recovery_prepare(number);
            return;
        }
        if (number == SegmentNumber::control()) {
            throw generations::SegmentRefused(generations::SegmentRefusal::number_taken);
        }
        std::lock_guard guard(s->cold);
        if (s->slots[detail::raw(number)].load(std::memory_order_acquire)) {
            auto &existing = attach_locked(s, number);
            admit(existing);
            return;
        }
        Catalog catalog(s->folder, kind_readers());
        auto common = header(s, false, number);
        std::optional<files::PhysicalFile> created_identity;
        const auto created =
            catalog.create_file(s->spec.naming, common,
                                encode_segment_header_v2(number, s->spec.tier, s->spec.capacity),
                                [&](File &file, const auto &) {
                                    file.allocate(s->spec.capacity.bytes());
                                    created_identity = file.physical();
                                });
        try {
            auto &attached = attach_locked(s, number);
            admit(attached);
        } catch (...) {
            const auto primary = std::current_exception();
            if (created.outcome != files::Creation::created) {
                std::rethrow_exception(primary);
            }
            auto *attached =
                s->slots[detail::raw(number)].exchange(nullptr, std::memory_order_acq_rel);
            if (attached) {
                std::erase_if(s->owned, [&](const auto &owned) { return owned.get() == attached; });
            }
            cleanup_created(s, created.name, *created_identity, primary);
        }
    }

    static generations::SegmentView create(context *s, SegmentNumber number,
                                           SegmentSize configured) {
        writable(s);
        if (configured != s->spec.capacity) {
            throw generations::SegmentRefused(generations::SegmentRefusal::invalid_size);
        }
        auto *segment = s->slots[detail::raw(number)].load(std::memory_order_acquire);
        if (segment) {
            throw generations::SegmentRefused(generations::SegmentRefusal::number_taken);
        }
        throw DatabaseRefused(Refusal::preparation_required, number);
    }

    void prepare_through(SegmentNumber last) {
        for (std::uint32_t n = 1; n <= detail::raw(last); ++n) {
            prepare_segment(SegmentNumber::at(static_cast<std::uint16_t>(n)));
        }
    }

    static generations::SegmentView allocation_view(context *s, SegmentNumber number) {
        if (s->activation_prepared) {
            throw DatabaseRefused(Refusal::activation_changed);
        }
        if (s->slots[detail::raw(number)].load(std::memory_order_acquire) == nullptr) {
            return generations::SegmentView::unknown();
        }
        return view(s, number);
    }

    // Exact placement simulation includes the publication descriptor. The
    // caller supplies the whole logical plan before starting application.
    void prepare_for(AllocationMark from,
                     std::span<const generations::AllocationRequest> requests) {
        auto candidate = from;
        const auto fit = [&](generations::AllocationRequest request) {
            const auto alignment = std::max(std::uint64_t{8}, detail::raw(request.alignment));
            if (request.bytes.is_zero() ||
                detail::raw(request.bytes) > detail::raw(state_->spec.capacity) - 8192) {
                throw store::AllocationRefused(store::AllocationFault::too_large);
            }
            if (alignment > 4096) {
                throw store::AllocationRefused(store::AllocationFault::alignment_too_large);
            }
            for (;;) {
                const auto payload = (detail::raw(candidate.next_free()) +
                                      sizeof(generations::AllocationMetadata) + alignment - 1) &
                                     ~(alignment - 1);
                if (payload <= detail::raw(state_->spec.capacity) &&
                    detail::raw(request.bytes) <= detail::raw(state_->spec.capacity) - payload) {
                    candidate = AllocationMark::at(
                        candidate.segment(),
                        base::ByteOffset::at(payload + detail::raw(request.bytes)));
                    return;
                }
                candidate = AllocationMark::at(candidate.segment().next(),
                                               base::ByteOffset::at(detail::first_object));
            }
        };
        for (auto request : requests) {
            fit(request);
        }
        fit({base::ByteCount::of<generations::GenerationDescriptor>(),
             base::Alignment::of<generations::GenerationDescriptor>()});
        prepare_through(candidate.segment());
    }

    static void register_allocation(context *s, SegmentNumber number, base::ByteOffset offset,
                                    base::ByteCount bytes,
                                    generations::AllocationMetadata *header) {
        auto *segment = s->slots[detail::raw(number)].load(std::memory_order_acquire);
        segment->allocations.insert(offset, bytes, header);
    }

    static generations::AllocationMetadata *allocation_at(context *s, SegmentNumber number,
                                                          base::ByteOffset offset) {
        if (number == SegmentNumber::control()) {
            return nullptr;
        }
        QSR_INC(allocation_at);
        auto segment_view = view(s, number);
        auto *segment = s->slots[detail::raw(number)].load(std::memory_order_acquire);
        return segment->allocations.find(segment_view, offset);
    }

#if QSR_C
    // QSR overlay (c): allocation_at with a view the caller already computed for
    // this (context, number); identical result, no second view().
    static generations::AllocationMetadata *
    allocation_at_in(context *s, SegmentNumber number, base::ByteOffset offset,
                     const generations::SegmentView &segment_view) {
        if (number == SegmentNumber::control()) {
            return nullptr;
        }
        QSR_INC(allocation_at);
        auto *segment = s->slots[detail::raw(number)].load(std::memory_order_acquire);
        return segment->allocations.find(segment_view, offset);
    }

    static std::uint64_t view_epoch(context *s) noexcept {
        return s->unmap_epoch.load(std::memory_order_acquire);
    }

    // QSR overlay (c, reader-only variant): only reader contexts use the memo.
    static bool view_cache_enabled(context *s) noexcept {
#if defined(QSR_C_READER_ONLY)
        return s->access == Access::reader;
#else
        static_cast<void>(s);
        return true;
#endif
    }

    // A view whose bounds can no longer change while it stays mapped: a sealed
    // segment with its seal record (end == used_end), or any admitted segment of
    // a reader context (readers never re-bound an admitted mapping).
    static bool stable_view(context *s, const generations::SegmentView &v) noexcept {
        return v.is_known() && (v.sealed_by().has_value() || s->access == Access::reader);
    }
#endif

    static void begin_generation(context *s, const generations::Checkpoint &previous) {
        writable(s);
        if (s->begun_checkpoint) {
            throw DatabaseRefused(Refusal::activation_changed);
        }
        s->begun_checkpoint = previous;
        s->prepared_origins.clear();
    }

    static void prepare_checkpoint(context *s, const generations::Checkpoint &previous,
                                   const generations::Checkpoint &candidate,
                                   std::span<const generations::UsedExtent> retained) {
        writable(s);
        if (!s->begun_checkpoint || *s->begun_checkpoint != previous) {
            throw DatabaseRefused(Refusal::activation_changed);
        }
        // Frozen replay verifies and rebinds its boundary while no body address
        // escapes the private writer. Retained originals are then immutable and
        // are excluded from all provisional header writes below.
        if (s->recovery_checkpoint) {
            s->recovery_checkpoint(previous, candidate, retained);
        }
        const CheckpointOrigin origin{detail::root_identity(*s->root_common),
                                      s->spec.incarnation,
                                      candidate.generation(),
                                      previous,
                                      current_head(s).anchor,
                                      s->staged_anchor};
        detail::validate_origin(origin);
        s->prepared_origins.clear();
        s->prepared_origins.reserve(retained.size());
        for (const auto extent : retained) {
            auto *segment = s->slots[detail::raw(extent.segment)].load(std::memory_order_acquire);
            if (!segment || detail::raw(extent.end) > segment->registration.capacity) {
                throw DatabaseRefused(Refusal::damaged, extent.segment);
            }
            if (segment->common.version.major != catalog::MajorVersion::of(2) ||
                segment->immutable.load(std::memory_order_acquire)) {
                continue;
            }
            segment->pending_opened_origin.reset();
            segment->pending_sealing_origin = origin;
            std::optional<CheckpointOrigin> opened;
            {
                std::lock_guard seal_guard(segment->seal_mutex);
                opened = segment->opened_origin;
            }
            if (!opened) {
                const auto bytes = segment->file.read(
                    segment->layout.kind.from + base::ByteCount::bytes(provisional_origin_offset),
                    base::ByteCount::bytes(checkpoint_origin_bytes));
                try {
                    opened = decode_origin(bytes);
                } catch (
                    const DatabaseRefused &) { /* An uncommitted/torn proposal grants no origin. */
                }
            }
            if (opened &&
                (opened->root != origin.root || opened->incarnation != origin.incarnation ||
                 opened->publication_generation > previous.generation())) {
                opened.reset();
            }
            const auto mark = previous.allocation_mark();
            const auto first_allocation = extent.segment > mark.segment() ||
                                          (extent.segment == mark.segment() &&
                                           detail::raw(mark.next_free()) == detail::first_object);
            if (!opened && first_allocation) {
                // This write is only a generation-tagged proposal. A failed
                // attempt cannot win the origin: the next writer compares its
                // target generation to the actual published base and replaces
                // it even when the same generation number is reused.
                const auto bytes = encode_origin(origin);
                segment->file.write_at(segment->layout.kind.from +
                                           base::ByteCount::bytes(provisional_origin_offset),
                                       bytes);
                opened = origin;
            }
            segment->pending_opened_origin = std::move(opened);
            s->prepared_origins.push_back(segment);
        }
    }

    static void prepare_publication(context *s, GenerationNumber generation,
                                    AllocationMark frontier,
                                    std::span<const generations::FrozenExtent> extents) {
        writable(s);
        check_writer_current(s);
        s->prepared.reserve(extents.size());
        s->prepared_frontier = frontier;
        for (auto extent : extents) {
            auto *segment = s->slots[detail::raw(extent.segment)].load(std::memory_order_acquire);
            if (!segment || detail::raw(extent.used_end) < detail::first_object ||
                detail::raw(extent.used_end) > segment->registration.capacity) {
                throw DatabaseRefused(Refusal::damaged, extent.segment);
            }
            std::lock_guard seal_guard(segment->seal_mutex);
            if (segment->immutable.load(std::memory_order_acquire)) {
                continue;
            }
            s->preparing = true;
            segment->mapping->make_read_only();
            segment->pending = SealRecord{extent.used_end, base::Crc32c::of({}), generation};
            segment->sealed_generation.store(detail::raw(generation), std::memory_order_release);
            segment->registration.end.store(detail::raw(extent.used_end),
                                            std::memory_order_release);
            segment->immutable.store(true, std::memory_order_release);
            segment->job = JobPhase::prepared;
            s->prepared.push_back(segment);
        }
        // Visible frontier changes only after successful publication.
        static_cast<void>(frontier);
    }

    static void publication_succeeded(context *s) noexcept {
        for (auto *segment : s->prepared_origins) {
            std::lock_guard seal_guard(segment->seal_mutex);
            segment->opened_origin = std::move(segment->pending_opened_origin);
            segment->sealing_origin = std::move(segment->pending_sealing_origin);
        }
        s->prepared_origins.clear();
        s->begun_checkpoint.reset();
        s->pending_head.reset();
        s->staged_anchor.reset();
        for (auto *segment : s->prepared) {
            std::lock_guard seal_guard(segment->seal_mutex);
            segment->logically_sealed.store(true, std::memory_order_release);
            segment->job = JobPhase::queued;
        }
        s->prepared.clear();
        s->preparing = false;
        if (s->prepared_frontier) {
            s->frontier.store(detail::raw(s->prepared_frontier->segment()),
                              std::memory_order_release);
        }
    }

    static void abandon_publication(context *s) noexcept {
        for (auto *segment : s->prepared_origins) {
            segment->pending_opened_origin.reset();
            segment->pending_sealing_origin.reset();
        }
        s->prepared_origins.clear();
        s->begun_checkpoint.reset();
        s->pending_head.reset();
        s->staged_anchor.reset();
        if (s->preparing) {
            s->quarantined.store(true, std::memory_order_release);
        }
    }

    generations::SegmentView seal_segment(SegmentNumber number, GenerationNumber generation,
                                          base::ByteOffset used_end) {
        auto *s = state_.get();
        writable(s);
        const auto current = generations::Snapshot<SegmentFiles>::latest(*this);
        if (number == SegmentNumber::control() || number >= current.allocation_mark().segment() ||
            generation > current.generation()) {
            throw DatabaseRefused(Refusal::damaged, number);
        }
        static_cast<void>(view(number));
        std::lock_guard guard(s->cold);
        auto *segment = s->slots[detail::raw(number)].load(std::memory_order_acquire);
        std::lock_guard seal_guard(segment->seal_mutex);
        if (detail::raw(used_end) < detail::first_object ||
            detail::raw(used_end) > segment->registration.capacity) {
            throw DatabaseRefused(Refusal::damaged, number);
        }
        if ((segment->seal && segment->seal->used_end != used_end) ||
            (segment->pending && segment->pending->used_end != used_end)) {
            throw DatabaseRefused(Refusal::damaged, number);
        }
        if (!segment->pending && !segment->seal) {
            segment->mapping->make_read_only();
            segment->pending = SealRecord{used_end, base::Crc32c::of({}), generation};
            segment->sealed_generation.store(detail::raw(generation), std::memory_order_release);
            segment->registration.end.store(detail::raw(used_end), std::memory_order_release);
            segment->immutable.store(true, std::memory_order_release);
            segment->logically_sealed.store(true, std::memory_order_release);
            segment->job = JobPhase::queued;
        }
        const auto &record = segment->seal ? *segment->seal : *segment->pending;
        return generations::SegmentView::bounded(segment->mapping->base(), used_end)
            .metadata(number, s->spec.tier, s->spec.capacity, generations::Sealing::sealed,
                      record.generation);
    }

    std::optional<GenerationNumber> sealed_by(SegmentNumber number) const {
        auto *s = state_.get();
        std::lock_guard guard(s->cold);
        auto &segment = attach_locked(s, number);
        const auto seal =
            read_seal(segment.file.read(segment.layout.kind.from +
                                            base::ByteCount::bytes(detail::seal_offset),
                                        base::ByteCount::bytes(detail::seal_bytes)),
                      s->spec.capacity);
        if (seal) {
            return seal->generation;
        }
        std::lock_guard seal_guard(segment.seal_mutex);
        if (segment.pending && segment.job >= JobPhase::queued) {
            return segment.pending->generation;
        }
        return {};
    }

    std::vector<SegmentCertificate> certificates() const {
        auto *s = state_.get();
        Catalog catalog(s->folder, kind_readers());
        const auto inventory = catalog.scan();
        const auto *database = inventory.database(s->spec.naming.handle.database);
        if (!database) {
            throw DatabaseRefused(Refusal::missing);
        }
        std::vector<SegmentCertificate> result;
        for (const auto &known : database->segments(s->spec.naming.handle.unit)) {
            if (known.header.coordinates.working_set() != s->spec.set) {
                continue;
            }
            auto file = s->folder.open(known.name, {files::FileAccess::read_only});
            auto certificate = inspect_certificate(file, known);
            if (certificate) {
                if (certificate->opened.root != root_identity() ||
                    certificate->opened.incarnation != s->spec.incarnation) {
                    throw DatabaseRefused(Refusal::wrong_working_set, certificate->number);
                }
                result.push_back(std::move(*certificate));
            }
        }
        return result;
    }

    SealCheck check_seal(SegmentNumber number) const {
        auto *s = state_.get();
        std::lock_guard guard(s->cold);
        auto &segment = attach_locked(s, number);
        const auto seal =
            read_seal(segment.file.read(segment.layout.kind.from +
                                            base::ByteCount::bytes(detail::seal_offset),
                                        base::ByteCount::bytes(detail::seal_bytes)),
                      s->spec.capacity);
        if (!seal) {
            return SealCheck::not_sealed;
        }
        const auto count = detail::raw(seal->used_end) - detail::first_object;
        const auto crc = base::Crc32c::of(
            {reinterpret_cast<const std::uint8_t *>(segment.mapping->base() + detail::first_object),
             static_cast<std::size_t>(count)});
        return crc == seal->checksum ? SealCheck::matches : SealCheck::differs;
    }

    SealResult seal_next() {
        auto *s = state_.get();
        if (s->access == Access::reader) {
            throw DatabaseRefused(Refusal::read_only);
        }
        Segment *selected = nullptr;
        bool guard_only = false;
        std::optional<SealRecord> request;
        std::optional<SealRecord> durable;
        std::optional<CheckpointOrigin> opened_origin;
        std::optional<CheckpointOrigin> sealing_origin;
        {
            std::lock_guard guard(s->cold);
            for (const auto &segment : s->owned) {
                std::lock_guard seal_guard(segment->seal_mutex);
                if (segment->job != JobPhase::queued &&
                    segment->job != JobPhase::protection_failed) {
                    continue;
                }
                guard_only = segment->job == JobPhase::protection_failed;
                request = segment->pending;
                durable = segment->seal;
                opened_origin = segment->opened_origin;
                sealing_origin = segment->sealing_origin;
                segment->job = JobPhase::working;
                selected = segment.get();
                break;
            }
        }
        if (!selected) {
            return {SealProgress::idle, {}, {}};
        }
        const auto complete = [&](JobPhase phase, const std::optional<SealRecord> &record) {
            std::lock_guard seal_guard(selected->seal_mutex);
            selected->seal = record;
            selected->job = phase;
        };
        try {
            // Fresh handles make failures retryable without bypassing Files'
            // poisoned-sync rule. Identity is checked before every write.
            std::optional<File> fresh;
            if (!s->recovery_prepare) {
                fresh.emplace(s->folder.open(selected->name, {files::FileAccess::read_write}));
            }
            auto &file = fresh ? *fresh : selected->file;
            if (file.physical() != selected->physical) {
                throw DatabaseRefused(Refusal::damaged, selected->registration.number);
            }
            if (guard_only) {
                file.make_read_only();
                complete(JobPhase::durable, durable);
                return {SealProgress::completed, selected->registration.number, {}, durable};
            }
            auto mapping = Mapping::map(file, base::Alignment::bytes(detail::slice_bytes),
                                        files::MappingAccess::read_only);

            struct Image {
                File &file;
                Mapping &mapping;
                Segment &segment;
                const std::optional<CheckpointOrigin> &opened_origin;
                const std::optional<CheckpointOrigin> &sealing_origin;

                void make_read_only() {
                    mapping.make_read_only();
                }

                auto checksum(base::ByteOffset at, base::ByteCount count) {
                    return base::Crc32c::of(
                        {reinterpret_cast<const std::uint8_t *>(mapping.base() + detail::raw(at)),
                         static_cast<std::size_t>(detail::raw(count))});
                }

                void make_durable(base::ByteOffset at, base::ByteCount count) {
                    mapping.make_durable(at, count);
                }

                void write_seal(base::ByteOffset at, base::ByteView bytes) {
                    file.write_at(at, bytes);
                    if (opened_origin && sealing_origin) {
                        const auto capacity =
                            SegmentSize::of(base::ByteCount::bytes(segment.registration.capacity));
                        const auto seal = read_seal(bytes, capacity);
                        if (!seal) {
                            throw DatabaseRefused(Refusal::damaged, segment.registration.number);
                        }
                        const SegmentCertificate certificate{
                            segment.common,
                            segment.registration.number,
                            read_segment_header(
                                file.read(segment.layout.kind.from, segment.layout.kind.count))
                                .tier,
                            capacity,
                            *seal,
                            *opened_origin,
                            *sealing_origin};
                        file.write_at(segment.layout.kind.from +
                                          base::ByteCount::bytes(segment_certificate_offset),
                                      encode_certificate(certificate));
                    }
                }

                void sync_seal() {
                    file.sync();
                }

                void protect_file() {
                    file.make_read_only();
                }
            } image{file, mapping, *selected, opened_origin, sealing_origin};

            auto result = finish_seal(
                image, selected->registration.number,
                selected->layout.kind.from + base::ByteCount::bytes(detail::seal_offset), *request);
            complete(result.progress == SealProgress::completed ? JobPhase::durable
                                                                : JobPhase::protection_failed,
                     result.durable_seal);
            return result;
        } catch (...) {
            complete(guard_only ? JobPhase::protection_failed : JobPhase::queued, durable);
            if (guard_only) {
                return {SealProgress::protection_failed, selected->registration.number,
                        std::current_exception(), durable};
            }
            throw;
        }
    }

    static void refresh_seals(context *s, AllocationMark frontier) {
        writable(s);
        s->frontier.store(detail::raw(frontier.segment()), std::memory_order_release);
        std::lock_guard guard(s->cold);
        for (const auto &segment : s->owned) {
            auto seal =
                read_seal(segment->file.read(segment->layout.kind.from +
                                                 base::ByteCount::bytes(detail::seal_offset),
                                             base::ByteCount::bytes(detail::seal_bytes)),
                          s->spec.capacity);
            if (seal || segment->registration.number < frontier.segment()) {
                std::lock_guard seal_guard(segment->seal_mutex);
                if (segment->mapping) {
                    segment->mapping->make_read_only();
                }
                segment->immutable.store(true, std::memory_order_release);
                segment->logically_sealed.store(true, std::memory_order_release);
                if (seal) {
                    segment->registration.end.store(detail::raw(seal->used_end),
                                                    std::memory_order_release);
                }
                if (seal) {
                    segment->sealed_generation.store(detail::raw(seal->generation),
                                                     std::memory_order_release);
                }
            }
        }
    }

    void refresh_seals(AllocationMark frontier) {
        refresh_seals(state_.get(), frontier);
    }

    static void begin_write(context *s, AllocationMark frontier) {
        if (s->activation_prepared) {
            throw DatabaseRefused(Refusal::activation_changed);
        }
        check_writer_current(s);
        refresh_seals(s, frontier);
    }

    Trust trust() const {
        auto *s = state_.get();
        if (standing() == Standing::replaced) {
            return Trust::not_trusted;
        }
        auto bytes = s->root_file->read(s->root_layout->kind.from +
                                            base::ByteCount::bytes(detail::boot_offset),
                                        base::ByteCount::bytes(detail::boot_bytes));
        if (bytes.size() != detail::boot_bytes || !detail::checksum_good(bytes, 72)) {
            return Trust::not_trusted;
        }
        const auto length = detail::get(bytes, 0);
        if (length == 0 || length > 64) {
            return Trust::not_trusted;
        }
        const auto boot = files::BootIdentity::from_bytes(
            base::ByteView(bytes).subspan(8, static_cast<std::size_t>(length)));
        return boot == s->boot.current() ? Trust::trusted : Trust::not_trusted;
    }

    void record_boot() {
        auto *s = state_.get();
        writable(s);
        if (s->activation_prepared) {
            throw DatabaseRefused(Refusal::activation_changed);
        }
        const auto boot = s->boot.current();
        base::Bytes bytes(detail::boot_bytes, 0);
        detail::put(bytes, 0, boot.bytes().size());
        std::copy(boot.bytes().begin(), boot.bytes().end(), bytes.begin() + 8);
        detail::checksum(bytes, 72);
        s->root_file->write_at(
            s->root_layout->kind.from + base::ByteCount::bytes(detail::boot_offset), bytes);
    }

    Availability availability() const noexcept {
        return generations::detail::wire(
                   word(state_.get(), detail::ready_offset).load(std::memory_order_acquire)) == 1
                   ? Availability::ready
                   : Availability::rebuilding;
    }

    void mark_rebuilding() {
        writable(state_.get());
        word(state_.get(), detail::ready_offset).store(0, std::memory_order_release);
    }

    RootSnapshot snapshot() const {
        auto *s = state_.get();
        auto bytes =
            s->root_file->read(s->root_layout->kind.from,
                               base::ByteCount::bytes(detail::root_first_object -
                                                      detail::raw(s->root_layout->kind.from)));
        const auto head = current_head(s);
        const auto encoded = detail::encode_head(head, s->root_common->file);
        const auto common_size = static_cast<std::size_t>(detail::raw(s->root_layout->kind.from));
        // Mapped publication is authoritative for live heads. File writes and
        // mapped writes need not be coherent on every supported filesystem.
        for (const auto offset : detail::head_offsets) {
            std::copy(encoded.begin(), encoded.end(),
                      bytes.begin() + static_cast<std::ptrdiff_t>(offset - common_size));
        }
        detail::put(bytes, detail::ready_offset,
                    generations::detail::wire(
                        word(s, detail::ready_offset).load(std::memory_order_acquire)));
        detail::put(bytes, detail::replaced_offset,
                    generations::detail::wire(
                        word(s, detail::replaced_offset).load(std::memory_order_acquire)));
        return read_root_kind(*s->root_common, bytes);
    }

    RootIdentity root_identity() const {
        return detail::root_identity(*state_->root_common);
    }
    enum class Activation { ready, replaced, consumed, not_durable, changed, missing_predecessor };

    class CurrentReplay {
        friend class SegmentFiles;
        std::shared_ptr<context> state_;
        RootLineage lineage_;

        CurrentReplay(std::shared_ptr<context> state, RootLineage lineage)
            : state_(std::move(state)), lineage_(std::move(lineage)) {}

      public:
        CurrentReplay(const CurrentReplay &) = delete;
        CurrentReplay &operator=(const CurrentReplay &) = delete;
        CurrentReplay(CurrentReplay &&) noexcept = default;
        CurrentReplay &operator=(CurrentReplay &&) = delete;

        ~CurrentReplay() {
            if (state_) {
                state_->current_replay = false;
            }
        }
    };

    class CurrentReplayReady {
        friend class SegmentFiles;
        std::shared_ptr<context> state_;
        std::uint64_t epoch_;
        bool consumed_ = false;

        explicit CurrentReplayReady(std::shared_ptr<context> state)
            : state_(std::move(state)),
              epoch_(
                  word(state_.get(), detail::publication_offset).load(std::memory_order_acquire)) {}

      public:
        CurrentReplayReady(const CurrentReplayReady &) = delete;
        CurrentReplayReady &operator=(const CurrentReplayReady &) = delete;
        CurrentReplayReady(CurrentReplayReady &&) noexcept = default;
        CurrentReplayReady &operator=(CurrentReplayReady &&) = delete;

        ~CurrentReplayReady() {
            if (state_ && !consumed_) {
                state_->activation_prepared = false;
                state_->current_replay = false;
            }
        }

        Activation publish() && noexcept {
            if (!state_ || consumed_) {
                return Activation::consumed;
            }
            consumed_ = true;
            // Keep the backing pin in this object. Releasing its last pin
            // here could unmap/close native resources after visibility.
            auto *s = state_.get();
            s->activation_prepared = false;
            s->current_replay = false;
            if (word(s, detail::replaced_offset).load(std::memory_order_acquire) != 0) {
                return Activation::replaced;
            }
            if (word(s, detail::publication_offset).load(std::memory_order_acquire) != epoch_) {
                return Activation::changed;
            }
            word(s, detail::ready_offset)
                .store(generations::detail::wire(1), std::memory_order_release);
            return Activation::ready;
        }
    };

    CurrentReplay begin_current_replay(const RootSnapshot &observed) {
        auto *s = state_.get();
        writable(s);
        if (s->control_only || s->current_replay || s->activation_prepared || s->pending_head) {
            throw DatabaseRefused(Refusal::activation_changed);
        }
        const auto root = snapshot();
        if (root.availability() != Availability::ready || root.standing() != Standing::current ||
            observed.availability() != Availability::ready ||
            observed.standing() != Standing::current || root.identity() != observed.identity() ||
            root.head() != observed.head() || root.lineage() != observed.lineage() ||
            root.common() != observed.common() || root.lineage().phase != RootPhase::active ||
            trust() != Trust::trusted) {
            throw DatabaseRefused(Refusal::activation_changed);
        }
        CurrentReplay token(state_, root.lineage());
        s->current_replay = true;
        word(s, detail::ready_offset).store(0, std::memory_order_release);
        return token;
    }

    CurrentReplayReady prepare_current_ready(CurrentReplay &&token, const RootHead &final_head) {
        auto *s = state_.get();
        writable(s);
        if (token.state_.get() != s || !s->current_replay || s->activation_prepared ||
            s->pending_head) {
            throw DatabaseRefused(Refusal::activation_changed);
        }
        const auto root = snapshot();
        if (root.head() != final_head || root.lineage() != token.lineage_ ||
            root.standing() != Standing::current ||
            root.availability() != Availability::rebuilding || trust() != Trust::trusted) {
            throw DatabaseRefused(Refusal::activation_changed);
        }
        static_cast<void>(generations::Snapshot<SegmentFiles>::candidate(*this));
        CurrentReplayReady ready(state_);
        s->activation_prepared = true;
        token.state_.reset();
        return ready;
    }

    Activation complete_current_replay(CurrentReplay &&token, const RootHead &final_head) {
        auto ready = prepare_current_ready(std::move(token), final_head);
        return std::move(ready).publish();
    }

    class ActivationToken {
        friend class SegmentFiles;
        std::shared_ptr<context> state_;
        RootHead head_;
        RootLineage lineage_;
        std::uint64_t epoch_;
        bool durable_ = false;
        bool predecessor_durable_ = false;

        ActivationToken(std::shared_ptr<context> state, RootHead head, RootLineage lineage)
            : state_(std::move(state)), head_(std::move(head)), lineage_(std::move(lineage)),
              epoch_(
                  word(state_.get(), detail::publication_offset).load(std::memory_order_acquire)) {}

      public:
        ActivationToken(const ActivationToken &) = delete;
        ActivationToken &operator=(const ActivationToken &) = delete;
        ActivationToken(ActivationToken &&) noexcept = default;
        ActivationToken &operator=(ActivationToken &&) = delete;

        ~ActivationToken() {
            if (state_) {
                state_->activation_prepared = false;
            }
        }

        const RootHead &head() const noexcept {
            return head_;
        }

        const RootLineage &lineage() const noexcept {
            return lineage_;
        }

        RootIdentity identity() const {
            return detail::root_identity(*state_->root_common);
        }

        bool durable() const noexcept {
            return durable_;
        }
    };

    ActivationToken prepare_activation(const RootHead &final_head) {
        auto *s = state_.get();
        writable(s);
        if (s->control_only) {
            throw DatabaseRefused(Refusal::control_only);
        }
        if (s->activation_prepared || s->pending_head ||
            availability() != Availability::rebuilding) {
            throw DatabaseRefused(Refusal::activation_changed);
        }
        if (standing() == Standing::replaced) {
            throw DatabaseRefused(Refusal::replaced);
        }
        const auto root = snapshot();
        if (root.standing() == Standing::replaced || root.head() != final_head ||
            trust() != Trust::trusted) {
            throw DatabaseRefused(Refusal::activation_changed);
        }
        static_cast<void>(generations::Snapshot<SegmentFiles>::candidate(*this));
        auto lineage = root.lineage();
        if (lineage.phase != RootPhase::active || lineage.intent != final_head) {
            lineage.revision = lineage.revision.next();
        }
        lineage.phase = RootPhase::active;
        lineage.intent = final_head;
        {
            std::lock_guard guard(s->cold);
            for (const auto &segment : s->owned) {
                if (!segment->mapping) {
                    auto &attached = attach_locked(s, segment->registration.number);
                    admit(attached);
                } else if (segment->has_seal() &&
                           !segment->admitted.load(std::memory_order_acquire)) {
                    admit(*segment);
                }
            }
        }
        ActivationToken token(state_, final_head, std::move(lineage));
        s->activation_prepared = true;
        return token;
    }

    void make_candidate_durable(ActivationToken &token) {
        auto *s = state_.get();
        writable(s);
        if (token.state_.get() != s || availability() != Availability::rebuilding ||
            standing() == Standing::replaced || current_head(s) != token.head_) {
            throw DatabaseRefused(Refusal::activation_changed);
        }
        token.durable_ = false;
        const auto lineage = detail::encode_lineage(token.lineage_, token.identity());
        const auto head = detail::encode_head(token.head_, token.identity().file);
        for (const auto &segment : s->owned) {
            const auto sealed = segment->has_seal();
            if (sealed && segment->admitted.load(std::memory_order_acquire)) {
                GYLDAN_LOG_DEBUG(s->logger, "mapped.durability_skipped", "file",
                                 files::diagnostic_path(segment->name.native()), "reason",
                                 "sealed_body_admitted", "sealed", true, "admitted", true);
                // Admission verified the seal/body through the independent
                // integrity path. Its body was durable before that seal was
                // written; a read-only reopened handle needs no new flush.
                continue;
            }
            if (segment->mapping) {
                GYLDAN_LOG_DEBUG(s->logger, "mapped.durability_requested", "file",
                                 files::diagnostic_path(segment->name.native()), "reason",
                                 "activation_unsealed_body", "sealed", sealed, "admitted",
                                 segment->admitted.load(std::memory_order_acquire));
                segment->mapping->make_durable(base::ByteOffset::zero(),
                                               segment->mapping->length());
            }
        }
        GYLDAN_LOG_DEBUG(s->logger, "mapped.durability_requested", "reason", "activation_root");
        s->root_mapping->make_durable(base::ByteOffset::zero(), s->root_mapping->length());
        s->root_file->write_at(
            base::ByteOffset::at(detail::head_offsets[detail::head_index(token.head_.sequence)]),
            head);
        s->root_file->write_at(
            base::ByteOffset::at(
                detail::lineage_offsets[detail::lineage_index(token.lineage_.revision)]),
            lineage);
        s->root_file->sync();
        token.durable_ = true;
        GYLDAN_LOG_INFO(s->logger, "mapped.activation_durable");
    }

  private:
    void mark_replaced_snapshot(const RootSnapshot &successor) {
        auto *s = state_.get();
        writable(s);
        const auto own = snapshot();
        const auto successor_id = successor.identity();
        if (successor.lineage().predecessor != own.identity() ||
            successor.lineage().incarnation != own.lineage().incarnation.next() ||
            successor_id.database != own.identity().database ||
            successor_id.unit != own.identity().unit || successor_id.set == own.identity().set ||
            successor_id.file == own.identity().file ||
            successor.lineage().phase != RootPhase::active ||
            successor.lineage().intent != successor.head() ||
            successor.availability() != Availability::rebuilding ||
            successor.standing() != Standing::current) {
            throw DatabaseRefused(Refusal::invalid_lineage);
        }
        const SuccessorEvidence evidence{successor_id, successor.lineage().incarnation,
                                         successor.head()};
        auto lineage = own.lineage();
        if (!lineage.intent || lineage.phase == RootPhase::prepared) {
            throw DatabaseRefused(Refusal::invalid_lineage);
        }
        if (lineage.successor && lineage.successor != evidence) {
            throw DatabaseRefused(Refusal::invalid_lineage);
        }
        if (!lineage.successor) {
            lineage.revision = lineage.revision.next();
        }
        lineage.phase = RootPhase::replaced;
        lineage.successor = evidence;
        const auto bytes = detail::encode_lineage(lineage, own.identity());
        std::array<std::uint8_t, 16> flags{};
        detail::root_put(flags, 0, 1);
        word(s, detail::ready_offset).store(0, std::memory_order_release);
        word(s, detail::replaced_offset)
            .store(generations::detail::wire(1), std::memory_order_release);
        s->root_file->write_at(
            s->root_layout->kind.from + base::ByteCount::bytes(detail::replaced_offset), flags);
        s->root_file->write_at(
            base::ByteOffset::at(detail::lineage_offsets[detail::lineage_index(lineage.revision)]),
            bytes);
        s->root_file->sync();
    }

  public:
    void mark_replaced_durable(ActivationToken &successor) {
        if (!successor.state_ || !successor.durable_) {
            throw DatabaseRefused(Refusal::activation_not_durable);
        }
        SegmentFiles candidate(successor.state_);
        mark_replaced_snapshot(candidate.snapshot());
        successor.predecessor_durable_ = true;
    }

    void confirm_predecessor(ActivationToken &token, File &file,
                             const catalog::KnownFile &observed) {
        // A visible replacement record from an interrupted same-boot process
        // is not itself evidence of a completed durability barrier.
        file.sync();
        const auto predecessor = inspect_root<Mapping>(file, observed);
        if (token.state_.get() != state_.get() || !token.lineage_.predecessor ||
            *token.lineage_.predecessor != predecessor.identity() ||
            predecessor.standing() != Standing::replaced ||
            predecessor.lineage().phase != RootPhase::replaced ||
            predecessor.lineage().successor !=
                SuccessorEvidence{token.identity(), token.lineage_.incarnation, token.head_}) {
            throw DatabaseRefused(Refusal::invalid_lineage);
        }
        token.predecessor_durable_ = true;
    }

    Activation activate(ActivationToken &&token) noexcept {
        if (!token.state_) {
            return Activation::consumed;
        }
        auto *s = state_.get();
        if (token.state_.get() != s) {
            return Activation::changed;
        }
        if (!token.durable_) {
            return Activation::not_durable;
        }
        if (token.lineage_.predecessor && !token.predecessor_durable_) {
            return Activation::missing_predecessor;
        }
        if (word(s, detail::replaced_offset).load(std::memory_order_acquire) != 0) {
            return Activation::replaced;
        }
        if (word(s, detail::publication_offset).load(std::memory_order_acquire) != token.epoch_) {
            return Activation::changed;
        }
        word(s, detail::ready_offset)
            .store(generations::detail::wire(1), std::memory_order_release);
        s->activation_prepared = false;
        token.state_.reset();
        return Activation::ready;
    }

    class ReadyActivation {
        friend class SegmentFiles;
        std::shared_ptr<context> state_;
        ActivationToken token_;

        ReadyActivation(SegmentFiles space, ActivationToken token)
            : state_(space.pin()), token_(std::move(token)) {}

      public:
        ReadyActivation(const ReadyActivation &) = delete;
        ReadyActivation(ReadyActivation &&) = default;

        Activation publish() && noexcept {
            return SegmentFiles(state_).activate(std::move(token_));
        }
    };

    ReadyActivation prepare_ready() {
        auto token = prepare_activation(current_head(state_.get()));
        make_candidate_durable(token);
        return ReadyActivation(*this, std::move(token));
    }

    void publish_ready() {
        auto prepared = prepare_ready();
        if (std::move(prepared).publish() != Activation::ready) {
            throw DatabaseRefused(Refusal::replaced);
        }
    }

    void mark_replaced() {
        writable(state_.get());
        word(state_.get(), detail::ready_offset).store(0, std::memory_order_release);
        word(state_.get(), detail::replaced_offset)
            .store(generations::detail::wire(1), std::memory_order_release);
    }
};

static_assert(generations::DatabaseSpace<SegmentFiles<>>);
static_assert(generations::SealingProvider<SegmentFiles<>>);
static_assert(generations::CheckpointProvider<SegmentFiles<>>);
} // namespace gyldan::mapped
