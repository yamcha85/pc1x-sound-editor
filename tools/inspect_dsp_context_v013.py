#!/usr/bin/env python3
"""Research-only DSP context inspector: PC2 editor evidence aligned to PC1X candidates.

Never infers PC1X sound behavior or a universal DSP/Clipping codec.
No file writing, MIDI, SysEx transmission, or firmware operation.
"""
from __future__ import annotations

COMMON=290
STRIDE=232
DSP1_CODES={0x02:"2POLE LOWPASS",0x03:"BANDPASS FILT",0x04:"NOTCH FILTER",0x33:"PARA MID"}
DSP2_ALG2_SAMPLES={0x13:"SHAPER",0x14:"DIST"}
LOWPASS_SOLAR_SAMPLES={0x01:"Medium",0x02:"None",0x05:"Medium",0x06:"None"}

def inspect_dsp_context(body:bytes, layer_index:int, *, pc2_solar_reference:bool=False)->dict:
    """Inspect candidate raw offsets. Labels are samples of PC2 GUI, NEVER PC1X readings.

    pc2_solar_reference should be True only when the caller independently
    knows this is the tested Solar Lead Natural ON PC2 editor context.
    """
    if layer_index not in range(4):
        raise ValueError("layer_index must be 0..3")
    start=COMMON+STRIDE*layer_index
    if len(body)<start+STRIDE:
        raise ValueError("Body too short for selected 232-byte candidate layer")
    algorithm=body[start+180]
    raw1=body[start+183]
    raw2=body[start+199]
    related=body[start+227]
    dsp1_label=DSP1_CODES.get(raw1)
    dsp2_label=DSP2_ALG2_SAMPLES.get(raw2) if algorithm==2 else None
    clip_label=LOWPASS_SOLAR_SAMPLES.get(related) if pc2_solar_reference and algorithm==1 and raw1==2 else None
    return {
        "layer":layer_index+1,
        "base_candidate_offset":start,
        "algorithm_candidate":{"offset":start+180,"relative_offset":180,"raw_hex":f"{algorithm:02X}","label":None,"unknown_role":True},
        "dsp1_candidate":{"offset":start+183,"relative_offset":183,"raw_hex":f"{raw1:02X}",
          "pc2_editor_sample_label":dsp1_label,"label_proves_pc1x_effect":False,
          "observed_codes_context":"Solar Lead PC2 Manager; names are examples, not global DSP codes"},
        "dsp2_candidate":{"offset":start+199,"relative_offset":199,"raw_hex":f"{raw2:02X}",
          "pc2_editor_sample_label_if_algorithm2":dsp2_label,
          "label_proves_pc1x_effect":False,"alg2_context_is_candidate":True},
        "clipping_related_candidate":{"offset":start+227,"relative_offset":227,"raw_hex":f"{related:02X}",
          "pc2_gui_sample_if_explicit_solar_reference":clip_label,
          "bit_0x04_meaning":"unknown","full_codec_known":False},
        "provenance":["EDITOR_PC2","PC1X_ALIGNMENT_CANDIDATE"],
        "device_pc1x_dsp_verified":False,
        "pc1x_os202_compatibility_verified":False,
    }
