"""Consultive, read-only tests for observed PC1X DSP selector combinations."""
from contextlib import redirect_stdout
import io
import json
import os
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))

from tools.inspect_dsp_context_v013 import (  # noqa: E402
    DspDomainError,
    _local_reference_path,
    classify_dsp_combination,
    load_local_dsp_corpus,
    main,
    summarize_dsp_rows,
    validate_aggregate_summaries,
)
from tools import sound_inspection_extended as extension  # noqa: E402


def layer(algorithm,dsp1,dsp2):
    return {
        extension.ALGORITHM:algorithm,
        extension.DSP1:dsp1,
        extension.DSP2:dsp2,
    }


def synthetic_summary():
    rows=[
        layer(1,2,15),
        layer(1,2,15),
        layer(1,2,16),
        layer(1,3,15),
        layer(2,15,60),
        layer(4,23,42),
        layer(4,23,42),
        layer(4,23,42),
    ]
    return summarize_dsp_rows(
        rows,
        corpus_context={
            "model":"Kurzweil PC1X",
            "os_version":"1.01",
            "population":"synthetic fixture",
        },
    )


LOCALAPPDATA=os.environ.get("LOCALAPPDATA")
LOCAL_CORPUS_AVAILABLE=bool(
    LOCALAPPDATA
    and all(
        (Path(LOCALAPPDATA)/"Pc1xResearch"/relative).is_file()
        for relative in (
            Path("PC1X-153/firmware.bin"),
            Path("PC1X-064/object-provenance-final.json"),
            Path("C-PC1X-086/conditional_domain.json"),
            Path("C-PC1X-087/domain_support.json"),
        )
    )
)


class InspectDspDomainTests(unittest.TestCase):
    def test_summary_is_json_serializable_and_keeps_marginal_and_joint_support(self):
        summary=synthetic_summary()

        self.assertEqual(8,summary["layers"])
        self.assertEqual(
            {"2":3,"3":1},
            {str(code):count for code,count in summary["algorithms"][1]["dsp1_code_support"].items()},
        )
        self.assertEqual(2,summary["algorithms"][1]["joint_support"]["2:15"])
        self.assertEqual(3,summary["algorithms"][4]["layers"])
        self.assertEqual(
            3,
            summary["algorithms"][4]["joint_support"]["23:42"],
        )
        json.dumps(summary)

    def test_classifies_observed_and_marks_algorithm_four_low_sample(self):
        result=classify_dsp_combination(synthetic_summary(),4,23,42,"1.01")

        self.assertEqual("observed_in_corpus",result["classification"])
        self.assertEqual(3,result["support"]["algorithm_layers"])
        self.assertEqual(3,result["support"]["combination_layers"])
        self.assertEqual("low_sample",result["support"]["sample_support"])
        self.assertFalse(result["editing_authorized"])
        self.assertIn("supplied corpus summary",result["reason"])
        self.assertIn("not authenticated",result["reason"])
        self.assertNotIn("pinned corpus",result["reason"])

    def test_absence_is_not_incompatibility_even_when_both_codes_are_seen(self):
        result=classify_dsp_combination(synthetic_summary(),1,3,16,"1.01")

        self.assertEqual("not_observed_in_corpus",result["classification"])
        self.assertEqual(1,result["support"]["dsp1_code_layers"])
        self.assertEqual(1,result["support"]["dsp2_code_layers"])
        self.assertEqual(0,result["support"]["combination_layers"])
        self.assertTrue(result["absence_is_not_incompatibility"])
        self.assertIn("supplied corpus summary",result["reason"])
        self.assertIn("not evidence of incompatibility",result["reason"])

    def test_unknown_algorithm_os_mismatch_and_invalid_raw_values(self):
        summary=synthetic_summary()

        unknown_algorithm=classify_dsp_combination(summary,99,1,2,"1.01")
        self.assertEqual("unknown",unknown_algorithm["classification"])
        self.assertIsNone(unknown_algorithm["support"])

        wrong_os=classify_dsp_combination(summary,1,2,15,"2.02")
        self.assertEqual("unknown",wrong_os["classification"])
        self.assertIn("not covered",wrong_os["reason"])

        invalid_byte=classify_dsp_combination(summary,1,256,15,"1.01")
        self.assertEqual("unknown",invalid_byte["classification"])
        self.assertIsNone(invalid_byte["support"])

    def test_summary_rejects_missing_candidate_fields(self):
        with self.assertRaises(DspDomainError):
            summarize_dsp_rows([{"dsp1_function_selector_candidate":2}])

    def test_manifest_paths_cannot_escape_local_research_root(self):
        with self.assertRaises(DspDomainError):
            _local_reference_path("%LOCALAPPDATA%/../../outside.json",ROOT)

    def test_aggregate_validator_rejects_disagreement(self):
        summary=synthetic_summary()
        c086={
            "layers":8,
            "algorithm_values":[1,2,4],
            "editing_authorized":False,
            "semantics_causality_writability":"UNKNOWN",
            "dsp1_domain_per_algorithm":{
                "1":{"layers":4,"values":[2,3]},
                "2":{"layers":1,"values":[15]},
                "4":{"layers":3,"values":[23]},
            },
            "dsp2_domain_per_algorithm":{
                "1":{"layers":4,"values":[15,16]},
                "2":{"layers":1,"values":[60]},
                "4":{"layers":3,"values":[42]},
            },
        }
        c087={
            "layers":8,
            "algorithms":[1,2,4],
            "editing_authorized":False,
            "semantics_causality_writability":"UNKNOWN",
            "per_algorithm":{
                str(algorithm):{
                    field:{
                        "layers":row["layers"],
                        "codes":{
                            str(code):count
                            for code,count in row[f"{field}_code_support"].items()
                        },
                    }
                    for field in ("dsp1","dsp2")
                }
                for algorithm,row in summary["algorithms"].items()
            },
        }

        self.assertTrue(validate_aggregate_summaries(summary,c086,c087))
        c087["per_algorithm"]["1"]["dsp1"]["codes"]["2"]=99
        with self.assertRaises(DspDomainError):
            validate_aggregate_summaries(summary,c086,c087)

    def test_cli_json_emits_consultive_classification(self):
        output=io.StringIO()
        with patch(
            "tools.inspect_dsp_context_v013.load_local_dsp_corpus",
            return_value=synthetic_summary(),
        ), redirect_stdout(output):
            status=main([
                "--algorithm","4",
                "--dsp1","23",
                "--dsp2","42",
                "--os","1.01",
                "--json",
            ])

        self.assertEqual(0,status)
        document=json.loads(output.getvalue())
        self.assertEqual("observed_in_corpus",document["classification"])
        self.assertFalse(document["editing_authorized"])

    @unittest.skipUnless(LOCAL_CORPUS_AVAILABLE,"hash-pinned local corpus is unavailable")
    def test_local_corpus_matches_aggregates_and_reports_algorithm_four_support(self):
        summary=load_local_dsp_corpus()

        self.assertEqual(416,summary["layers"])
        self.assertEqual(
            {1:219,2:194,4:3},
            {
                algorithm:row["layers"]
                for algorithm,row in summary["algorithms"].items()
            },
        )
        self.assertEqual(
            ["C-PC1X-086","C-PC1X-087"],
            summary["validated_aggregates"],
        )
        algorithm_four=classify_dsp_combination(summary,4,23,42,"1.01")
        self.assertEqual("observed_in_corpus",algorithm_four["classification"])
        self.assertEqual(3,algorithm_four["support"]["combination_layers"])
        self.assertEqual("low_sample",algorithm_four["support"]["sample_support"])

        algorithm_one=summary["algorithms"][1]
        unobserved=next(
            (dsp1,dsp2)
            for dsp1 in algorithm_one["dsp1_code_support"]
            for dsp2 in algorithm_one["dsp2_code_support"]
            if f"{dsp1}:{dsp2}" not in algorithm_one["joint_support"]
        )
        not_observed=classify_dsp_combination(summary,1,*unobserved,"1.01")
        self.assertEqual("not_observed_in_corpus",not_observed["classification"])
        self.assertEqual(0,not_observed["support"]["combination_layers"])
        self.assertTrue(not_observed["absence_is_not_incompatibility"])

        mismatch=classify_dsp_combination(summary,4,23,42,"2.02")
        self.assertEqual("unknown",mismatch["classification"])


if __name__=="__main__":
    unittest.main()
