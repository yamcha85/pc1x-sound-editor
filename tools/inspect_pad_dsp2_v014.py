#!/usr/bin/env python3
"""Read-only display hints from PC2 GUI samples for a PC1X candidate Program.

Do not treat sample labels as verified PC1X physical sound settings.
"""
from __future__ import annotations
BASE=290
STRIDE=232
PAD={0:"0 dB",1:"6 dB",2:"12 dB"}
DSP2_ALG2={0x13:"SHAPER",0x14:"DIST",0x1B:"SW+SHP"}

def inspect_pad_dsp2(body:bytes, layer_index:int, *, pc2_solar_algorithm1_confirmed:bool=False, pc2_algorithm2_confirmed:bool=False)->dict:
    if not 0 <= layer_index < 4:
        raise ValueError("Layer index must be 0..3")
    start=BASE+STRIDE*layer_index
    if len(body) < start+STRIDE:
        raise ValueError("Body too short")
    pad=body[start+226]
    dsp2=body[start+199]
    algorithm=body[start+180]
    return {
      "layer":layer_index+1,
      "amplification_pad_candidate":{"offset":start+226,"relative":226,"raw_hex":f"{pad:02X}","pc2_sample_label":PAD.get(pad) if pc2_solar_algorithm1_confirmed else None,"not_a_pc1x_measurement":True},
      "dsp2_candidate":{"offset":start+199,"relative":199,"raw_hex":f"{dsp2:02X}","pc2_sample_label":DSP2_ALG2.get(dsp2) if pc2_algorithm2_confirmed and algorithm==2 else None,"not_a_pc1x_measurement":True},
      "clipping_related_candidate":{"offset":start+227,"relative":227,"raw_hex":f"{body[start+227]:02X}","bit_0x04_meaning":"unknown"},
      "evidence":"EDITOR_PC2 context-dependent; PC1X OS1.01 structural candidate only",
      "device_pc1x_dsp_verified":False,
    }
