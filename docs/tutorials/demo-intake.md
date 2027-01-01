# Import a local replay candidate

[Source review](source-review.md) · [Local API](../api/local-v1.md#review-and-import) · [Storage policy](../../specs/27-storage-management.md) · [Recovery](job-recovery.md)

## Before selecting files

Use the [local console environment](command-center.md). Place only approved copies in the private project-relative `demos/inbox` folder. Keep originals and their permission records separately. The first launch after upgrade takes a private snapshot of an idle older catalog. A busy or incompatible database must be reconciled first.

The authenticated picker shows basenames, file counts, sizes and short-lived handles. It never accepts a browser path. Select one file, several files or a folder. Overlapping selections collapse to one set. A folder covers its current file identities. Adding a file later cannot extend a grant. Replacing, renaming or modifying a selected file requires a new selection. A constant filename cannot prove that the bytes stayed the same.

## From inbox to registry

1. Open **Datasets → Sources**. Use **Add source** if a source already exists. Select a folder or individual files. **Choose files** and dropping files match local names, sizes and modification times against the inbox. Nothing is uploaded. If a match is ambiguous, identify the exact entry in the inbox list or isolate the approved copies in a separate folder first.
2. Choose the category, provider and retention rule. Check the selected count and size, then choose **Register source**. A new selection starts without permission. Open **Review permission** and check the [evidence and terms](source-review.md). Select the purpose, decision, applicable basis and reviewer. Enter the private record's 32-character lowercase hexadecimal reference. If required, set the expiry in local time. Confirm the scope and choose **Save decision**.
3. Only allow **Intake** if the record covers every selected file. For a reviewed developer test, use **Personal → Developer test fixture** and the **Fixture terms** basis. This provider allows only intake. A successful decision enables **Preview files**. The preview checks structure and hashes in a separate process. If the CPU slot is busy, try again when it is free. **Cancel preview** never schedules an import.
4. Review each numbered entry, its byte count, available map and build, exclusions and duplicate hints. The conservative peak includes the selection, staging for its largest candidate and 1 MiB for recovery. Remaining space accounts for other holds. Clear a checkbox to omit a candidate. The service checks the subset and reserves space again at dispatch.
5. Choose **Import selected** once. Follow each member in **Intake queue**. Search by map, ID or issue, or filter by status. An existing digest is a hint until both the selected source and the stored copy verify. A repeat can add an origin or receipt while keeping one content object.
6. Choose **Inspect** on an imported or duplicate row. In **Registry**, search by map, build, ID or digest. Sort by date, size or map. Review the exact size, SHA-256, **Provenance** and **Metadata gaps**. The first view loads up to 100 records per list. Choose **Load more** for older entries and their source reviews. A failed refresh hides details until a current read succeeds.

A header check establishes a **candidate** only. It supplies no round audit, timeline, roster, match-group identity or training approval. Group review is required even for different digests. A restricted record hides its digest and header. If approval expires, is replaced or is withdrawn, check the exact source review before further work. See the [repeat import check](../devlogs/005-demo-intake.md).

## Supported inputs and limits

The [pilot profile](../../src/synapse/acquisition/limits.py) uses binary units. The picker scans at most 512 entries, four folder levels below the inbox, for up to five seconds. Each selection covers at most 32 files. Handles and previews expire after ten minutes. A preview has 45 seconds and each copy has 180 seconds plus a short supervisor shutdown allowance.

| Input | Checks |
| --- | --- |
| Source 2 `.dem` | At most 1.5 GiB. Check magic, uncompressed file header, bounded protobuf fields, CS2 identifier and the addressed file-info envelope. An absent or unsafe map stays unknown. No chat, identities, packets, game paths or rendered assets enter the catalog. |
| Classic `.zip` | Up to 2 GiB per container, 512 KiB for its central directory, 128 members per selection, 1.5 GiB per member and 4 GiB total expanded content. Stored and raw DEFLATE data only. Enforce a 100× ratio ceiling, actual lengths and CRC. A malformed directory rejects that archive. Unsafe members are excluded independently where the directory remains reliable. |
| Other containers and remote URLs | No general downloader, RAR, ZIP64, nested archive, multipart or encrypted input support. [Prepare a supported local replay package](local-replays.md) separately before review. The app never starts a shell or retrieves a provider URL. |

Unsafe names include traversal, device paths, alternate streams, links, case collisions and file/directory conflicts. A rejected preview row shows a reason. If other candidates are confirmed, the queue preserves that rejection as a quarantine receipt. No bytes from that row are extracted into a named file.

## Interruptions and recovery

- **Worker busy or paused by pressure.** Let the active job release the single slot. Resolve the storage or hardware warning before retrying. Never remove live locks or holds.
- **Cancel or close.** A cancelled item is excluded. Closing the tab leaves confirmed work running. A service restart checks the worker lock before fencing an abandoned attempt. Unfinished bytes stay in the private vault for review. They count toward disk use and are never published by filename.
- **Retry.** Retry an individual failed, cancelled or interrupted item. The coordinator rechecks the exact selection, grant and digest and restarts that member at byte zero. No trusted mid-member resume format exists. It leaves finished siblings intact.
- **Damaged or missing copy.** Preserve the original, the affected vault and its catalog. Reconcile against independently retained verified bytes. The service will not overwrite a damaged object. On startup the service checks authorized copies for up to five seconds. The idle worker then checks each pending copy once, with a 180-second budget per object. New work takes priority between objects. Unverified files remain unavailable. A repeat import can verify an intact existing object.
- **Changed or withdrawn permission.** Stop use and follow the private retention review. A fresh grant needs a new preview. A catalog backup contains review references and receipts. Demo bytes, inbox and evidence need independent private backups. An isolated restore requires fresh grants.

The [tests](../../tests/integration/test_intake.py) exercise actual HTTP requests and spawned work with generated bytes. They require no game client, model, external service or real recording.
