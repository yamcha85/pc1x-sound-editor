# Original preset 001 — Aurora Lead (design specification, NOT SysEx)

Status: **creative specification only**. Intended for PC1X User Program after a safe, proven codec and explicitly approved physical test. Not a claim that all parameters are supported by PC1X OS 1.01.

## Musical goal
A warm, expressive, clearly articulated monophonic-style lead suitable for melodic lines, with strong fundamental, controlled brightness, smooth sustain and restrained ambience. Original design, not a reproduction of any artist's proprietary patch.

## Desired audible behavior
- **Attack:** immediate but not percussive; each note speaks clearly without an audible click.
- **Body:** full low-mid fundamental with modest upper harmonics; no harsh resonance.
- **Dynamics:** brighter/stronger on higher velocity if supported; preserve playable response otherwise.
- **Sustain:** stable, slight expressive motion without uncontrolled pitch drift.
- **Release:** short-to-medium musical tail, no excessive overlap.
- **Performance:** modulation wheel for gradual vibrato and expression pedal for volume only *if those assignments are actually supported and verified*.
- **Effects:** subtle chorus/delay and restrained reverb only where proven controllable; dry sound must remain usable.

## Translation into real Program
1. Choose an existing **user-owned, backed-up PC1X Program** as a documented source, without publishing its proprietary raw bytes.
2. Identify only verified writable fields and their OS 1.01 ranges/encodings; map this specification into those fields. If any desired parameter is unverified, leave its original bytes unchanged and note the audible compromise.
3. Generate candidate bytes only from a proven serializer; compare source vs candidate, permit only allowlisted byte changes, verify framing/checksum, ensure readback/rollback procedure.
4. **Do not create a fabricated installable .syx** from inferred PC2 offsets or synthetic metadata. If 0 fields are verified writable, trial B remains blocked and this document is only a sound-design brief.

## Acceptance by listening (only after separate explicit approval)
The new Program should be audibly distinct from the source, with controlled attack, warm sustained lead tone and predictable modulation. If not demonstrably distinct or any transfer verification fails, mark trial B inconclusive and restore source.
