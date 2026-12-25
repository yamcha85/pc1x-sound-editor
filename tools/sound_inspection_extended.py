"""Bounded structural fields and evidence metadata for inspection reports v3."""

from dataclasses import dataclass


VERSION = "pc1x-sound-inspection/3"
KEYMAP = "keymap_id_candidate"
SECONDARY = "stereo_keymap_selector_b_candidate"
ALGORITHM = "structure.dsp_algorithm_selector"
DSP1 = "dsp1_function_selector_candidate"
DSP2 = "dsp2_function_selector_candidate"
FILTER = "filter_coarse_candidate_unverified"

BLOCKS = {0x40: (150, 32), 0x50: (182, 16), 0x51: (198, 16), 0x52: (214, 16)}
ENVELOPE_BLOCKS = {0x20: (70, 16), 0x21: (102, 16)}
ALL_BLOCKS = {**BLOCKS, **ENVELOPE_BLOCKS}


@dataclass(frozen=True)
class Field:
    label: str
    tag: int
    offset: int
    width: int = 1


V2_FIELDS = {
    KEYMAP: Field("Main keymap candidate", 0x40, 12, 2),
    SECONDARY: Field("Secondary BE16 candidate", 0x40, 8, 2),
    ALGORITHM: Field("DSP algorithm selector (structural)", 0x40, 30),
    DSP1: Field("DSP1 function selector candidate", 0x50, 1),
    DSP2: Field("DSP2 function selector candidate", 0x51, 1),
    FILTER: Field("Filter Coarse candidate", 0x50, 2),
    "filter_source1_candidate": Field("Filter Source 1 candidate", 0x50, 6),
    "filter_source1_depth_candidate": Field("Filter Source 1 Depth candidate", 0x50, 7),
    "filter_depth_source_selector_candidate": Field("Filter Depth Source candidate", 0x50, 8),
    "filter_min_depth_candidate": Field("Filter Minimum Depth candidate", 0x50, 9),
    "filter_max_depth_candidate": Field("Filter Maximum Depth candidate", 0x50, 10),
    "filter_source2_candidate": Field("Filter Source 2 candidate", 0x50, 11),
    "dsp1_clipping_related_byte_candidate": Field("DSP byte +227 candidate", 0x52, 13),
}
ENVELOPE_FIELDS = {
    "ampenv_natural_flag_candidate": Field("AmpEnv Natural candidate", 0x20, 2),
    "env_control_attack_adjust_candidate": Field("Env Control Attack Adjust candidate", 0x20, 3),
    "env_control_release_adjust_candidate": Field("Env Control Release Adjust candidate", 0x20, 12),
    "ampenv_loop_selector_and_count_candidate": Field("AmpEnv Loop/Count candidate", 0x21, 1),
    "ampenv_attack1_level_candidate": Field("AmpEnv Attack 1 level candidate", 0x21, 2),
    "ampenv_attack1_segment_time_candidate": Field("AmpEnv Attack 1 time candidate", 0x21, 3),
    "ampenv_attack2_level_candidate": Field("AmpEnv Attack 2 level candidate", 0x21, 4),
    "ampenv_attack2_segment_time_candidate": Field("AmpEnv Attack 2 time candidate", 0x21, 5),
    "ampenv_attack3_level_candidate": Field("AmpEnv Attack 3 level candidate", 0x21, 6),
    "ampenv_attack3_segment_time_candidate": Field("AmpEnv Attack 3 time candidate", 0x21, 7),
    "ampenv_decay3_level_candidate": Field("AmpEnv Decay 3 level candidate", 0x21, 8),
    "ampenv_decay3_segment_time_candidate": Field("AmpEnv Decay 3 time candidate", 0x21, 9),
    "ampenv_release1_level_candidate": Field("AmpEnv Release 1 level candidate", 0x21, 10),
    "ampenv_release1_segment_time_candidate": Field("AmpEnv Release 1 time candidate", 0x21, 11),
    "ampenv_release2_level_candidate": Field("AmpEnv Release 2 level candidate", 0x21, 12),
    "ampenv_release2_segment_time_candidate": Field("AmpEnv Release 2 time candidate", 0x21, 13),
    "ampenv_release3_segment_time_candidate": Field("AmpEnv Release 3 time candidate", 0x21, 15),
}
FIELDS = {**V2_FIELDS, **ENVELOPE_FIELDS}
ENVELOPE_FIELD_IDS = frozenset(ENVELOPE_FIELDS)


def catalog_check(atlas):
    for field_id, field in FIELDS.items():
        if field_id == ALGORITHM:
            if field_id in atlas or any(row["relative_offset"] == 180 for row in atlas.values()):
                raise ValueError("DSP selector has an atlas entry; review its structural ID")
            continue
        row = atlas.get(field_id)
        coordinate = ALL_BLOCKS[field.tag][0] + field.offset
        if row is None or (row["relative_offset"], row["width_bytes"]) != (coordinate, field.width):
            raise ValueError(f"extended field disagrees with the v0.14 atlas: {field_id}")
        if field.width == 2 and row.get("endian") != "big":
            raise ValueError(f"extended BE16 field disagrees with the v0.14 atlas: {field_id}")


def expanded_blocks(layer):
    blocks = {
        tag: layer[start:start + size]
        for tag, (start, size) in ALL_BLOCKS.items()
        if start + size <= len(layer) and layer[start] == tag
    }
    # Form 1 has fixed layer widths, with the three adjacent DSP tags as a joint layout check.
    if not {0x50, 0x51, 0x52} <= blocks.keys():
        return {tag: blocks[tag] for tag in ENVELOPE_BLOCKS if tag in blocks}
    return blocks


def compact_blocks(record, end, tags, sizes):
    blocks = {}
    ambiguous = set()
    positions = {}
    for position, tag in tags:
        if tag not in ALL_BLOCKS:
            continue
        _, width = ALL_BLOCKS[tag]
        if tag in positions or sizes.get(tag) != width or position + width > end:
            ambiguous.add(tag)
        positions[tag] = position
    for tag, position in positions.items():
        if tag not in ambiguous:
            blocks[tag] = record[position:position + sizes[tag]]
    if 0x40 in blocks and (0x50 not in blocks or positions[0x50] != positions[0x40] + 32):
        del blocks[0x40]
    return blocks


def raw_fields(blocks):
    return {
        field_id: int.from_bytes(blocks[field.tag][field.offset:field.offset + field.width], "big")
        for field_id, field in FIELDS.items() if field.tag in blocks
    }


def origin(field, factory):
    if factory:
        return f"bounded compact tag 0x{field.tag:02X} +{field.offset}, {field.width} byte(s), big-endian"
    coordinate = ALL_BLOCKS[field.tag][0] + field.offset
    return f"observed Form 1 layer +{coordinate}, {field.width} byte(s), big-endian"


def editing_evidence(field_id):
    if field_id in ENVELOPE_FIELD_IDS:
        subject = "this OS/layer's envelope or ENVCTRL consumer, exact field meaning, legal domain and control effect"
    elif field_id == KEYMAP:
        subject = "this OS and layer's resource consumer, allowed IDs and controlled audible effect"
    elif field_id == SECONDARY:
        subject = "secondary-field activation, same-layout consumer and allowed resource IDs"
    elif field_id == ALGORITHM:
        subject = "this OS and layer's active DSP routing, legal algorithm/slot combinations and audible effect"
    elif field_id in (DSP1, DSP2, "dsp1_clipping_related_byte_candidate"):
        subject = "the active DSP slot consumer, valid codes and control effect in this algorithm and OS"
    else:
        subject = "the active filter consumer, source mapping, scale and allowed domain in this algorithm and OS"
    return f"Verify {subject}, then a scoped write/readback and byte-identical rollback."


def field_references(field_id, factory, present):
    references = []
    if field_id in ENVELOPE_FIELD_IDS:
        field = FIELDS[field_id]
        if field.tag == 0x20:
            references.append({
                "class": "raw", "source": "PC1X-140 / PC1X-163",
                "scope": "Tag 0x20 is a bounded 16-byte raw block aligned to the expanded geometry in 11/11 examined layers; OS 1.01 dispatch, ENVCTRL semantics and coefficient meaning are not established.",
            })
        else:
            references.append({
                "class": "raw", "source": "PC1X-115 / PC1X-153",
                "scope": "Tag 0x21 is a bounded 16-byte raw block aligned to expanded and historical layers 8/8; timing meaning, Natural-branch behavior and writability are not established.",
            })
    elif field_id == KEYMAP:
        if factory and present:
            references.append({"class": "modeled_lookup", "source": "PC1X-108",
                               "scope": "Three modeled PC1 OS 2.02 witnesses reached a family 133 record. "
                                        "The report does not associate this raw ID with a sample."})
        references.append({"class": "pc2_label", "source": "atlas v0.14 / PC2 manual",
                           "scope": "PC2 table names are reference labels only. No name is assigned to this row."})
    elif field_id == SECONDARY:
        references.append({"class": "raw", "source": "PC1X-091",
                           "scope": "Secondary slot, with 5/7 compact-to-expanded matches in the two Primary tests. "
                                    "Stereo enablement and output side are unverified."})
    elif field_id == ALGORITHM:
        if factory and present:
            references.append({"class": "modeled_lookup", "source": "PC1X-116",
                               "scope": "Three modeled PC1 OS 2.02 witnesses selected a table record. "
                                        "Active PC1X routing is unverified."})
        references.append({"class": "pc2_label", "source": "PC1X-116 / PC2-009",
                           "scope": "Algorithm 1/2/3 are PC2 observations. No PC1X name is assigned."})
    elif field_id in (DSP1, DSP2, "dsp1_clipping_related_byte_candidate"):
        references.append({"class": "pc2_label", "source": "atlas v0.14",
                           "scope": "Any PC2 editor labels are scoped to their PC2 cases. No PC1X name is assigned."})
    return references
