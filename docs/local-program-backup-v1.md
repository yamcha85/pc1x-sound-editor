# Local Program backup envelope v1

Status: **local preservation and dry-run only; no Program modification or device restore.** This format does not prove PC1X/OS compatibility and is not a SysEx writer.

## Envelope

`schema_version` is exactly `pc1x-local-program-backup/1`.

| Field | Meaning |
|---|---|
| `notice` | Fixed warning that this is an original-byte backup, not an installable patch. |
| `metadata.source` | UI label `User-selected local file`; identifies how it entered the app, not a device. |
| `metadata.model` | `UNKNOWN`; the frame does not establish the instrument model. |
| `metadata.source_os` | `UNKNOWN`; the frame does not identify OS version. |
| `metadata.program_name_from_frame` | Printable name parsed from this observed frame form; not proof of slot identity. |
| `metadata.source_slot` | `UNKNOWN` unless separately established outside this format. |
| `metadata.proposed_destination_slot` | `UNKNOWN`; backup does not select or write a destination. |
| `metadata.sha256` | SHA-256 of the exact original framed bytes. |
| `original_frame_hex` | Lowercase hex of the exact validated original frame, not the in-memory draft. |

SAF `CreateDocument` writes only after the user chooses a destination. The app does not auto-upload, log, or commit the envelope. It may include proprietary Program data; keep it in user-controlled storage.

## Validation and limits

Parsing rejects unsupported schema versions, duplicate JSON keys, unknown envelope/metadata keys, oversized input (>12,000 characters), invalid hex, frames over 1,500 bytes, frames outside the observed parser contract, checksum/padding errors, hash mismatch, and a mismatch between parsed and recorded Program name. The checksum/form checks validate this *observed frame shape only*; they do not prove device identity or universal Kurzweil framing.

`preflight` reports unknown or mismatched source model, OS and destination, and always reports that restore is unavailable because there is no verified serializer/write path. No original bytes are mutated; serialization only receives a defensive copy of the original. The format has no `can_apply`, raw parameter offsets, installable patch, or MIDI fields.

All fixtures used in tests are generated synthetic codec vectors. No user dump or Program binary is stored in the repository.
