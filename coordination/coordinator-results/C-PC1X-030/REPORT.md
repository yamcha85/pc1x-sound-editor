# C-PC1X-030 — Original backup evidence boundaries

PC1X-008 reports one local-only original, unchanged SHA-256, 1419-byte frame, 1218 decoded bytes, four candidate layers and 224 matching raw projections.

| Gate | Result | Consequence |
|---|---|---|
| Original identity | SHA before/after equal | provenance only |
| Structure | checksum and four layers reported | read-only raw display |
| Independent decoder | NO: shared decoder | no independent binary proof |
| OS identification from bytes | NO: OS1.01 externally reported | no inferred OS support |
| Semantic parameter meaning | NOT PROVEN | no units/ranges inferred |
| PC1X write roundtrip | NOT PROVEN | no serialization permission |
| Hardware persistence | NOT PROVEN | no device validation |

**Invariant:** checksum success, 224 raw comparisons, and externally declared OS1.01 never imply write capability. Keep candidate fields visible but read-only until field-level independent evidence satisfies existing promotion gates. Allowlist remains 0/56.

Verified documentary consistency against PC1X-008 REPORT, manifest, audit metadata and task requirements. No code, Android or hardware test executed.
