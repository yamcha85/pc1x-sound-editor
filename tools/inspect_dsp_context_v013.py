#!/usr/bin/env python3
"""Research-only DSP inspector and observed-domain classifier for PC1X candidates.

PC2 editor labels remain examples; the OS 1.01 classifier reports corpus counts only.
Never infers sound semantics, compatibility, or a universal DSP/Clipping codec.
No file writing, MIDI/SysEx transmission, or firmware writes/flash.
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
for import_root in (str(ROOT/"tools"),str(ROOT)):
    if import_root not in sys.path:
        sys.path.insert(0,import_root)

COMMON=290
STRIDE=232
DSP1_CODES={0x02:"2POLE LOWPASS",0x03:"BANDPASS FILT",0x04:"NOTCH FILTER",0x33:"PARA MID"}
DSP2_ALG2_SAMPLES={0x13:"SHAPER",0x14:"DIST"}
LOWPASS_SOLAR_SAMPLES={0x01:"Medium",0x02:"None",0x05:"Medium",0x06:"None"}

# C-PC1X-086/087 published marginal supports; None means the exact count was
# not published. Derived from PR #90; this is not a map of valid values.
PUBLISHED_DSP_MARGINALS={
    1:(219,{2:99,3:23,4:21,5:27,7:6,9:None,11:13,51:22,61:5},
       {15:37,16:None,19:7,22:None,30:None,34:None,42:19,45:None,60:145}),
    2:(194,{15:56,16:6,19:None,20:None,22:38,23:None,27:None,34:10,41:5,45:25,60:39},
       {15:57,16:7,19:12,20:None,22:22,23:6,27:None,34:10,41:None,45:14,60:61}),
    4:(3,{23:3},{42:3}),
}


def _published_count_bounds(domain, code, total):
    if code not in domain:
        return [0,0]
    count=domain[code]
    if count is not None:
        return [count,count]
    # Each other listed code occurs at least once within this algorithm.
    return [1,total-sum(n if n is not None else 1 for other,n in domain.items() if other!=code)]


def _joint_support_bounds(left, right, total):
    """Return conservative joint support bounds for two marginal intervals."""
    return [max(0,left[0]+right[0]-total),min(left[1],right[1])]


def _joint_support_status(bounds):
    """Classify support without interpreting corpus absence as incompatibility."""
    return "observed" if bounds[0]>0 else "not_observed" if bounds[1]==0 else "unknown"


def published_dsp_advisory(model, os_version, algorithm, dsp1, dsp2):
    """Bound joint occurrences in published OS 1.01 factory marginals only."""
    result={"status":"unknown","scope":"factory_primary_os101_published_marginals",
            "sources":["C-PC1X-086","C-PC1X-087"],"method":"published_marginal_bounds",
            "compatibility":"unknown","editing_authorized":False,
            "algorithm_layers":None,"dsp1_support_bounds":None,"dsp2_support_bounds":None,
            "joint_support_bounds":None,"low_algorithm_support":None,
            "reason":"requires declared PC1X OS 1.01 and three valid raw byte codes"}
    if (model!="Kurzweil PC1X" or os_version!="1.01"
            or any(type(v) is not int or not 0<=v<=255 for v in (algorithm,dsp1,dsp2))):
        return result
    if algorithm not in PUBLISHED_DSP_MARGINALS:
        return {**result,"reason":"algorithm absent from the published factory marginals; validity unknown"}
    total,left,right=PUBLISHED_DSP_MARGINALS[algorithm]
    a=_published_count_bounds(left,dsp1,total)
    b=_published_count_bounds(right,dsp2,total)
    joint=_joint_support_bounds(a,b,total)
    status=_joint_support_status(joint)
    reason={"observed":"joint occurrence is guaranteed by published marginal bounds",
            "not_observed":"combination absent from the factory corpus; compatibility remains unknown",
            "unknown":"marginals do not establish joint occurrence"}[status]
    return {**result,"status":status,"algorithm_layers":total,"dsp1_support_bounds":a,
            "dsp2_support_bounds":b,"joint_support_bounds":joint,
            "low_algorithm_support":total<=3,"reason":reason}


class DspDomainError(ValueError):
    """Raised when pinned local evidence cannot support a consultive query."""


def summarize_dsp_rows(rows, *, corpus_context=None):
    """Build pure marginal and joint counts from already extracted layer fields."""
    from tools import sound_inspection_extended as extension

    algorithm_counts=Counter()
    dsp1_support={}
    dsp2_support={}
    joint_support={}
    for row in rows:
        values=(row.get(extension.ALGORITHM),row.get(extension.DSP1),row.get(extension.DSP2))
        if any(type(value) is not int or not 0 <= value <= 255 for value in values):
            raise DspDomainError("corpus layer is missing an integer algorithm/DSP1/DSP2 byte")
        algorithm,dsp1,dsp2=values
        algorithm_counts[algorithm]+=1
        dsp1_support.setdefault(algorithm,Counter())[dsp1]+=1
        dsp2_support.setdefault(algorithm,Counter())[dsp2]+=1
        joint_support.setdefault(algorithm,Counter())[(dsp1,dsp2)]+=1

    algorithms={}
    for algorithm in sorted(algorithm_counts):
        algorithms[algorithm]={
            "layers":algorithm_counts[algorithm],
            "dsp1_code_support":dict(sorted(dsp1_support[algorithm].items())),
            "dsp2_code_support":dict(sorted(dsp2_support[algorithm].items())),
            "joint_support":{
                f"{dsp1}:{dsp2}":count
                for (dsp1,dsp2),count in sorted(joint_support[algorithm].items())
            },
        }
    return {
        "layers":sum(algorithm_counts.values()),
        "corpus_context":corpus_context or {
            "model":"UNKNOWN",
            "os_version":"UNKNOWN",
            "population":"UNKNOWN",
        },
        "algorithms":algorithms,
    }


def validate_aggregate_summaries(summary, conditional_domains, code_support):
    """Fail closed unless recomputed marginals match the two accepted aggregates."""
    algorithms=summary["algorithms"]
    expected=sorted(algorithms)
    if (
        conditional_domains.get("layers") != summary["layers"]
        or code_support.get("layers") != summary["layers"]
        or conditional_domains.get("algorithm_values") != expected
        or code_support.get("algorithms") != expected
        or conditional_domains.get("editing_authorized") is not False
        or code_support.get("editing_authorized") is not False
        or conditional_domains.get("semantics_causality_writability") != "UNKNOWN"
        or code_support.get("semantics_causality_writability") != "UNKNOWN"
    ):
        raise DspDomainError("C-PC1X-086/087 summary metadata conflicts with the extracted corpus")

    for algorithm, row in algorithms.items():
        key=str(algorithm)
        c086_dsp1=conditional_domains.get("dsp1_domain_per_algorithm",{}).get(key)
        c086_dsp2=conditional_domains.get("dsp2_domain_per_algorithm",{}).get(key)
        c087=code_support.get("per_algorithm",{}).get(key)
        if not isinstance(c086_dsp1,dict) or not isinstance(c086_dsp2,dict) or not isinstance(c087,dict):
            raise DspDomainError(f"aggregate summary is missing algorithm {algorithm}")
        for field,aggregate in (("dsp1",c086_dsp1),("dsp2",c086_dsp2)):
            counts=row[f"{field}_code_support"]
            if (
                aggregate.get("layers") != sum(counts.values())
                or aggregate.get("values") != sorted(counts)
                or c087.get(field,{}).get("layers") != row["layers"]
                or c087.get(field,{}).get("codes") != {str(code):count for code,count in counts.items()}
            ):
                raise DspDomainError(f"recomputed {field} marginals conflict with aggregate algorithm {algorithm}")
    return True


def _local_reference_path(reference, local_app_data):
    prefix="%LOCALAPPDATA%/"
    if not isinstance(reference,str) or not reference.startswith(prefix):
        raise DspDomainError("expected a manifest reference rooted under %LOCALAPPDATA%")
    local_root=Path(local_app_data).resolve()
    candidate=(local_root/Path(reference[len(prefix):].replace("/",os.sep))).resolve()
    try:
        candidate.relative_to(local_root)
    except ValueError as exc:
        raise DspDomainError("manifest reference escapes the local research directory") from exc
    return candidate


def _read_verified_reference(reference, expected_sha256, local_app_data):
    path=_local_reference_path(reference,local_app_data)
    try:
        data=path.read_bytes()
    except OSError as exc:
        raise DspDomainError(f"required local-only source is missing: {path.name}") from exc
    if hashlib.sha256(data).hexdigest()!=expected_sha256:
        raise DspDomainError(f"local-only source hash mismatch: {path.name}")
    return data


def _load_verified_artifact(task_id, filename, local_app_data):
    manifest_path=ROOT/"coordination"/"coordinator-results"/task_id/"manifest.json"
    try:
        manifest=json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError,json.JSONDecodeError,UnicodeDecodeError) as exc:
        raise DspDomainError(f"cannot read {task_id} manifest") from exc
    if manifest.get("task")!=task_id:
        raise DspDomainError(f"unexpected manifest identity for {task_id}")
    matches=[
        artifact for artifact in manifest.get("artifacts",[])
        if artifact.get("storage")=="local_only"
        and Path(artifact.get("path","")).name==filename
    ]
    if len(matches)!=1:
        raise DspDomainError(f"{task_id} does not declare one local-only {filename}")
    artifact=matches[0]
    data=_read_verified_reference(artifact.get("path"),artifact.get("sha256"),local_app_data)
    if len(data)!=artifact.get("bytes"):
        raise DspDomainError(f"local-only artifact byte count mismatch: {task_id}/{filename}")
    try:
        payload=json.loads(data)
    except (json.JSONDecodeError,UnicodeDecodeError) as exc:
        raise DspDomainError(f"local-only artifact is not valid JSON: {task_id}/{filename}") from exc
    return manifest,payload


def _verify_catalog_is_read_only():
    path=ROOT/"android"/"app"/"src"/"main"/"assets"/"parameter_catalog.json"
    try:
        registry=json.loads(path.read_text(encoding="utf-8"))["registry"]
    except (OSError,json.JSONDecodeError,UnicodeDecodeError,KeyError,TypeError) as exc:
        raise DspDomainError("cannot read the Android parameter catalog") from exc
    parameters=registry.get("parameters",[])
    by_id={row.get("id"):row for row in parameters if isinstance(row,dict)}
    from tools import sound_inspection_extended as extension
    if (
        registry.get("candidate_count")!=56
        or registry.get("writable_count")!=0
        or len(parameters)!=56
        or len(by_id)!=56
    ):
        raise DspDomainError("catalog cardinality or read-only baseline changed")
    for ident in (extension.DSP1,extension.DSP2):
        access=by_id.get(ident,{}).get("access",{})
        if any(access.get(name) is not False for name in (
            "can_stage_edit","can_export_installable","can_transmit"
        )):
            raise DspDomainError(f"catalog access is not explicitly read-only for {ident}")


def load_local_dsp_corpus(local_app_data=None):
    """Load hash-pinned local corpus and aggregates; never writes or returns raw Programs."""
    local_app_data=local_app_data if local_app_data is not None else os.environ.get("LOCALAPPDATA")
    if not local_app_data:
        raise DspDomainError("LOCALAPPDATA is not configured")
    local_app_data=Path(local_app_data)
    _verify_catalog_is_read_only()
    c086_manifest,c086=_load_verified_artifact(
        "C-PC1X-086","conditional_domain.json",local_app_data
    )
    c087_manifest,c087=_load_verified_artifact(
        "C-PC1X-087","domain_support.json",local_app_data
    )
    inputs086=c086_manifest.get("verification",{}).get("inputs",{})
    inputs087=c087_manifest.get("verification",{}).get("inputs",{})
    if not inputs086 or inputs086!=inputs087:
        raise DspDomainError("C-PC1X-086/087 do not pin identical corpus inputs")
    for manifest,results in ((c086_manifest,c086_manifest.get("results",{})),
                             (c087_manifest,c087_manifest.get("results",{}))):
        if (
            results.get("layers")!=416
            or results.get("editing_authorized") is not False
            or results.get("semantics_causality_writability")!="UNKNOWN"
        ):
            raise DspDomainError(f"{manifest.get('task')} does not match the read-only 416-layer baseline")

    image=_read_verified_reference(inputs086["image"],inputs086["image_sha256"],local_app_data)
    provenance_bytes=_read_verified_reference(
        inputs086["provenance"],inputs086["provenance_sha256"],local_app_data
    )
    try:
        provenance=json.loads(provenance_bytes)
        sizes={
            int(key):value
            for key,value in provenance["details"]["native_loader"]["initialized_tag_sizes"].items()
        }
        from tools.inspect_sound import compact_layers
        from tools.pc1x_discovery.preset_alignment import primary_records
        rows=[
            layer
            for record in primary_records(image).values()
            for layer in compact_layers(record,sizes,extended=True)
        ]
    except (KeyError,TypeError,ValueError,json.JSONDecodeError) as exc:
        raise DspDomainError("pinned corpus could not be decoded by the existing inspector") from exc
    if len(rows)!=416:
        raise DspDomainError(f"expected 416 extracted layers, got {len(rows)}")

    summary=summarize_dsp_rows(
        rows,
        corpus_context={
            "model":"Kurzweil PC1X",
            "os_version":"1.01",
            "population":"factory Program corpus",
            "source_tasks":["C-PC1X-086","C-PC1X-087"],
        },
    )
    validate_aggregate_summaries(summary,c086,c087)
    summary["validated_aggregates"]=["C-PC1X-086","C-PC1X-087"]
    summary["editing_authorized"]=False
    return summary


def classify_dsp_combination(summary, algorithm, dsp1, dsp2, os_version):
    """Classify the supplied summary without attesting its source or authenticity."""
    context=summary.get("corpus_context",{})
    base={
        "schema":"pc1x-dsp-domain-observation/1",
        "query":{
            "algorithm_candidate_raw":algorithm,
            "dsp1_raw":dsp1,
            "dsp2_raw":dsp2,
            "requested_os":os_version,
        },
        "corpus_context":context,
        "editing_authorized":False,
        "interpretation":"Observed counts only; no semantics, valid range, compatibility or write permission is inferred.",
        "absence_is_not_incompatibility":True,
    }
    if (
        type(algorithm) is not int or type(dsp1) is not int or type(dsp2) is not int
        or any(value<0 or value>255 for value in (algorithm,dsp1,dsp2))
    ):
        return {
            **base,
            "classification":"unknown",
            "reason":"algorithm and DSP selector inputs must be unsigned raw-byte integers",
            "support":None,
        }
    if not isinstance(os_version,str) or os_version!=context.get("os_version"):
        return {
            **base,
            "classification":"unknown",
            "reason":f"requested OS context is not covered; corpus OS is {context.get('os_version','UNKNOWN')}",
            "support":None,
        }
    algorithm_row=summary.get("algorithms",{}).get(algorithm)
    if not isinstance(algorithm_row,dict):
        return {
            **base,
            "classification":"unknown",
            "reason":"algorithm candidate is absent from the observed corpus",
            "support":None,
        }
    dsp1_count=algorithm_row["dsp1_code_support"].get(dsp1,0)
    dsp2_count=algorithm_row["dsp2_code_support"].get(dsp2,0)
    joint_count=algorithm_row["joint_support"].get(f"{dsp1}:{dsp2}",0)
    algorithm_layers=algorithm_row["layers"]
    return {
        **base,
        "classification":"observed_in_corpus" if joint_count else "not_observed_in_corpus",
        "reason":(
            "exact tuple occurs in the supplied corpus summary; source is not authenticated by this classifier"
            if joint_count
            else "exact tuple does not occur in the supplied corpus summary; this is not evidence of incompatibility"
        ),
        "support":{
            "algorithm_layers":algorithm_layers,
            "dsp1_code_layers":dsp1_count,
            "dsp2_code_layers":dsp2_count,
            "combination_layers":joint_count,
            "sample_support":"low_sample" if algorithm_layers<=3 else "counts_only",
        },
    }


def _parse_raw_byte(text):
    try:
        value=int(text,0)
    except ValueError:
        try:
            value=int(text,10)
        except ValueError as exc:
            raise argparse.ArgumentTypeError("expected decimal or 0x-prefixed raw byte") from exc
    if not 0<=value<=255:
        raise argparse.ArgumentTypeError("expected unsigned raw byte 0..255")
    return value


def main(argv=None):
    parser=argparse.ArgumentParser(
        description="Read-only consultation of observed DSP1/DSP2 combinations in the pinned factory corpus."
    )
    parser.add_argument("--algorithm",type=_parse_raw_byte,required=True,help="raw algorithm candidate byte")
    parser.add_argument("--dsp1",type=_parse_raw_byte,required=True,help="raw DSP1 candidate byte")
    parser.add_argument("--dsp2",type=_parse_raw_byte,required=True,help="raw DSP2 candidate byte")
    parser.add_argument("--os",dest="os_version",required=True,help="OS context for the query, e.g. 1.01 or 2.02")
    parser.add_argument("--json",action="store_true",help="emit JSON")
    args=parser.parse_args(argv)
    try:
        summary=load_local_dsp_corpus()
    except DspDomainError as exc:
        parser.error(str(exc))
    result=classify_dsp_combination(
        summary,args.algorithm,args.dsp1,args.dsp2,args.os_version
    )
    if args.json:
        print(json.dumps(result,ensure_ascii=True,indent=2,sort_keys=True))
    else:
        support=result.get("support")
        if support is None:
            print(f"classification={result['classification']} | {result['reason']} | editable=NO")
        else:
            print(
                f"classification={result['classification']} | "
                f"algorithm N={support['algorithm_layers']} | "
                f"combination N={support['combination_layers']} | "
                f"support={support['sample_support']} | editable=NO"
            )
    return 0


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


if __name__=="__main__":
    raise SystemExit(main())
