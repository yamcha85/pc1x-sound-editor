#!/usr/bin/env python3
"""Bounded offline LFO/FUN reference models; never an audio or runtime emulator.

The numeric transforms are separated from observed compile contexts and runtime
claims. Unsupported contexts remain UNKNOWN, and no function writes or transmits.
"""
from __future__ import annotations

import argparse
import json


SCHEMA="pc1x-modulation-reference/1"
INSTRUMENT="Kurzweil PC1X"
OS_VERSION="2.02"
FACTORY_FORMAT="pinned_pc1_os202_primary_compact"
LFO_PHASE_WORDS=(0x0000,0x4000,0x8000,0xC000)
FUN_SATURATION_MIN=-32767
FUN_SATURATION_MAX=32767


def _is_u16(value):
    return type(value) is int and 0 <= value <= 0xFFFF


def signed_word(word):
    """Interpret one unsigned 16-bit word as signed two's-complement."""
    if not _is_u16(word):
        raise ValueError("expected an unsigned 16-bit word")
    return word if word < 0x8000 else word - 0x10000


def lfo_shape_word(phase_word, shape_code):
    """Apply the documented Shape 20/21 compiler transform to a phase word.

    The function is mathematical only: arbitrary 16-bit inputs are not asserted
    reachable by the PC1X compiler. Formula source: C-PC1X-071, checked against
    the recorded compile grid in PC1X-128.
    """
    if not _is_u16(phase_word):
        raise ValueError("phase_word must be an unsigned 16-bit word")
    if type(shape_code) is not int or shape_code not in (20,21):
        raise ValueError("only documented Shape codes 20 and 21 are modeled")

    doubled=2*signed_word(phase_word)
    result=doubled & 0xFFFF
    if doubled < -0x8000 or doubled > 0x7FFF:
        result ^= 0xFFFF
    if shape_code==21:
        result=signed_word(result)
        result=((result >> 1)+0x4000) >> 2
    return result & 0xFFFF


def fun_saturating_word(a_word,b_word,function_code):
    """Model signed ADD.W/SUB.W and the documented overflow limits.

    Operands are already-resolved raw words; source scaling/provenance and
    application to a live FUN instance are not established. On signed overflow,
    the observed code selects 0x7FFF for positive overflow and 0x8001 for
    negative overflow. An in-range exact result of 0x8000 is preserved.
    """
    if not _is_u16(a_word) or not _is_u16(b_word):
        raise ValueError("FUN operands must be unsigned 16-bit words")
    if type(function_code) is not int or function_code not in (1,2):
        raise ValueError("only documented ADD (1) and SUB (2) codes are modeled")

    a_signed=signed_word(a_word)
    b_signed=signed_word(b_word)
    operation="ADD" if function_code==1 else "SUB"
    exact=a_signed+b_signed if function_code==1 else a_signed-b_signed
    overflow=exact < -0x8000 or exact > 0x7FFF
    if exact > 0x7FFF:
        bounded=FUN_SATURATION_MAX
    elif exact < -0x8000:
        bounded=FUN_SATURATION_MIN
    else:
        bounded=exact
    result_word=bounded & 0xFFFF
    return {
        "status":"bounded_static_math_model",
        "function_code":function_code,
        "operation":operation,
        "a_word":a_word,
        "a_signed16":a_signed,
        "b_word":b_word,
        "b_signed16":b_signed,
        "exact_signed_result":exact,
        "signed16_overflow":overflow,
        "saturation_applied":overflow,
        "bounded_signed_result":bounded,
        "result_word":result_word,
        "result_word_hex":f"0x{result_word:04X}",
        "overflow_limits":{
            "negative_signed":FUN_SATURATION_MIN,
            "negative_word":"0x8001",
            "positive_signed":FUN_SATURATION_MAX,
            "positive_word":"0x7FFF",
        },
        "runtime_result_verified":False,
        "evidence":["PC1X-139 static ADD.W/SUB.W and overflow-limit report"],
    }


def _base_context(instrument,os_version,program,program_format,layer):
    return {
        "instrument":instrument,
        "os_version":os_version,
        "program":program,
        "program_format":program_format,
        "layer":layer,
    }


def _is_os202_factory_layer1(context):
    return (
        context.get("instrument")==INSTRUMENT
        and context.get("os_version")==OS_VERSION
        and context.get("program_format")==FACTORY_FORMAT
        and type(context.get("layer")) is int
        and context.get("layer")==1
    )


def _lfo_compile_case_observed(context,phase_word,shape_code):
    if not _is_os202_factory_layer1(context):
        return False
    if context.get("program")=="Solar Lead":
        return phase_word in LFO_PHASE_WORDS and shape_code in (20,21)
    if context.get("program")=="Piano & Strings":
        return phase_word in (0x0000,0x4000) and shape_code==20
    return False


def evaluate_lfo(context,phase_word,shape_code):
    """Return separate math, compile-evidence and runtime statuses for LFO."""
    context=dict(context or {})
    query={
        "phase_word":phase_word,
        "shape_code":shape_code,
    }
    result={
        "schema":SCHEMA,
        "model":"lfo_shape20_21",
        "context":context,
        "query":query,
        "editing_authorized":False,
        "runtime":{
            "status":"UNKNOWN",
            "reason":"PC1X-128 stops at writes to the compiled scratch block; no runtime reader or audio result is established.",
        },
    }
    try:
        initial_word=lfo_shape_word(phase_word,shape_code)
    except ValueError as exc:
        result.update({
            "mathematical_model":{"status":"UNKNOWN","reason":str(exc)},
            "compilation":{"status":"UNKNOWN","reason":"input is outside the documented numeric model"},
        })
        return result

    result["mathematical_model"]={
        "status":"computed",
        "initial_word":initial_word,
        "initial_word_hex":f"0x{initial_word:04X}",
        "evidence":["C-PC1X-071 mathematical derivation","PC1X-128 compile-grid vectors"],
        "reachability":"not inferred outside the compile cases listed below",
    }
    if _lfo_compile_case_observed(context,phase_word,shape_code):
        result["compilation"]={
            "status":"observed_context_match",
            "phase_word":phase_word,
            "shape_code":shape_code,
            "initial_word":initial_word,
            "evidence":["PC1X-128: Solar Lead grid and two Piano & Strings reference conditions"],
        }
    else:
        result["compilation"]={
            "status":"UNKNOWN",
            "reason":"program, OS, format, layer, phase word, or shape is outside the observed PC1X-128 compile contexts",
        }
    return result


def observe_fun_operation(context,function_code):
    """Identify only the structural operation in the documented FUN context."""
    context=dict(context or {})
    base={
        "status":"UNKNOWN",
        "function_code":function_code,
        "context":context,
    }
    if type(function_code) is not int or function_code not in (1,2):
        return {**base,"reason":"only function codes 1 and 2 have documented ADD.W/SUB.W records"}
    if not (
        _is_os202_factory_layer1(context)
        and context.get("program")=="Solar Lead"
    ):
        return {**base,"reason":"PC1X-139 operation evidence is scoped to Solar Lead, OS 2.02, factory layer 1"}
    return {
        **base,
        "status":"observed_structural_operation",
        "operation":"ADD.W" if function_code==1 else "SUB.W",
        "evidence":["PC1X-139: bounded static resource inspection"],
        "instance_runtime_link":"UNKNOWN",
    }


def evaluate_fun(context,function_code,a_word,b_word):
    """Return a bounded math candidate without claiming compile/runtime linkage."""
    context=dict(context or {})
    operation=observe_fun_operation(context,function_code)
    result={
        "schema":SCHEMA,
        "model":"fun_signed_word_add_sub",
        "context":context,
        "query":{
            "function_code":function_code,
            "a_word":a_word,
            "b_word":b_word,
        },
        "editing_authorized":False,
        "structural_operation":operation,
        "compilation":{
            "status":"UNKNOWN",
            "reason":"PC1X-139 did not root the selected resource and operand writers to this compiled FUN instance.",
        },
        "runtime":{
            "status":"UNKNOWN",
            "reason":"same-instance operands, output writer/consumer, source scaling, and runtime result remain unverified.",
        },
    }
    if operation["status"]!="observed_structural_operation":
        result["mathematical_model"]={
            "status":"UNKNOWN",
            "reason":"operation is not established for the requested context",
        }
        return result
    try:
        result["mathematical_model"]=fun_saturating_word(a_word,b_word,function_code)
    except ValueError as exc:
        result["mathematical_model"]={"status":"UNKNOWN","reason":str(exc)}
    return result


def _parse_integer(text):
    try:
        return int(text,0)
    except ValueError:
        try:
            return int(text,10)
        except ValueError as exc:
            raise argparse.ArgumentTypeError("expected decimal or 0x-prefixed integer") from exc


def _add_context_arguments(parser):
    parser.add_argument("--program",required=True,help="exact observed Program name")
    parser.add_argument("--format",dest="program_format",required=True,help="Program format identifier")
    parser.add_argument("--os",dest="os_version",required=True,help="OS version context")
    parser.add_argument("--layer",type=_parse_integer,required=True,help="1-based Program layer")


def build_parser():
    parser=argparse.ArgumentParser(
        description="Offline numeric LFO/FUN references; mathematical model, compilation and runtime are separate."
    )
    commands=parser.add_subparsers(dest="model",required=True)
    lfo=commands.add_parser("lfo",help="evaluate the mathematical Shape 20/21 transform")
    _add_context_arguments(lfo)
    lfo.add_argument("--phase-word",type=_parse_integer,required=True,help="unsigned 16-bit transform input")
    lfo.add_argument("--shape",type=_parse_integer,required=True,help="documented Shape code 20 or 21")
    fun=commands.add_parser("fun",help="evaluate the bounded ADD/SUB word model")
    _add_context_arguments(fun)
    fun.add_argument("--function",type=_parse_integer,required=True,help="documented function code 1=ADD, 2=SUB")
    fun.add_argument("--a-word",type=_parse_integer,required=True,help="unsigned 16-bit resolved operand word")
    fun.add_argument("--b-word",type=_parse_integer,required=True,help="unsigned 16-bit resolved operand word")
    return parser


def main(argv=None):
    args=build_parser().parse_args(argv)
    context=_base_context(
        INSTRUMENT,args.os_version,args.program,args.program_format,args.layer
    )
    if args.model=="lfo":
        result=evaluate_lfo(context,args.phase_word,args.shape)
    else:
        result=evaluate_fun(context,args.function,args.a_word,args.b_word)
    print(json.dumps(result,ensure_ascii=True,indent=2,sort_keys=True))
    return 0


if __name__=="__main__":
    raise SystemExit(main())
