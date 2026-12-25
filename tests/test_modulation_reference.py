"""Pure bounded LFO/FUN reference-model tests; no audio or device runtime."""
from contextlib import redirect_stdout
from collections import Counter
import io
import json
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))

from tools.modulation_reference import (  # noqa: E402
    FACTORY_FORMAT,
    INSTRUMENT,
    evaluate_fun,
    evaluate_lfo,
    fun_saturating_word,
    lfo_shape_word,
    main,
    observe_fun_operation,
    signed_word,
)


def context(program="Solar Lead",*,os_version="2.02",program_format=FACTORY_FORMAT,layer=1):
    return {
        "instrument":INSTRUMENT,
        "os_version":os_version,
        "program":program,
        "program_format":program_format,
        "layer":layer,
    }


class ModulationReferenceTests(unittest.TestCase):
    def test_archived_lfo_grid_and_reserved_program_cases(self):
        grid={
            20:(0x0000,0x7FFF,0xFFFF,0x8000),
            21:(0x1000,0x1FFF,0x0FFF,0x0000),
        }
        for shape,expected in grid.items():
            for phase_raw,initial_word in enumerate(expected):
                result=evaluate_lfo(context(),phase_raw<<14,shape)
                self.assertEqual("computed",result["mathematical_model"]["status"])
                self.assertEqual(initial_word,result["mathematical_model"]["initial_word"])
                self.assertEqual("observed_context_match",result["compilation"]["status"])
                self.assertEqual("UNKNOWN",result["runtime"]["status"])

        reserved=context("Piano & Strings")
        for phase_raw,expected in ((0,0x0000),(1,0x7FFF)):
            result=evaluate_lfo(reserved,phase_raw<<14,20)
            self.assertEqual("observed_context_match",result["compilation"]["status"])
            self.assertEqual(expected,result["compilation"]["initial_word"])

        unsupported=evaluate_lfo(reserved,0x4000,21)
        self.assertEqual("computed",unsupported["mathematical_model"]["status"])
        self.assertEqual("UNKNOWN",unsupported["compilation"]["status"])

    def test_exhaustive_16_bit_lfo_domain_matches_reference_properties(self):
        def reference(phase_word,shape):
            signed=phase_word if phase_word<0x8000 else phase_word-0x10000
            doubled=2*signed
            result=doubled&0xFFFF
            if doubled < -0x8000 or doubled > 0x7FFF:
                result ^= 0xFFFF
            if shape==21:
                signed_result=result if result<0x8000 else result-0x10000
                result=((signed_result>>1)+0x4000)>>2
            return result&0xFFFF

        shape20=[lfo_shape_word(word,20) for word in range(0x10000)]
        shape21=[lfo_shape_word(word,21) for word in range(0x10000)]
        self.assertEqual([reference(word,20) for word in range(0x10000)],shape20)
        self.assertEqual([reference(word,21) for word in range(0x10000)],shape21)
        self.assertEqual(0x10000,len(set(shape20)))
        self.assertEqual(0x2000,len(set(shape21)))
        self.assertEqual(0,min(shape21))
        self.assertEqual(0x1FFF,max(shape21))
        self.assertEqual({8},{*Counter(shape21).values()})

    def test_lfo_unknown_context_and_invalid_inputs_do_not_claim_compilation(self):
        result=evaluate_lfo(context(os_version="1.01"),0x4000,20)
        self.assertEqual("computed",result["mathematical_model"]["status"])
        self.assertEqual("UNKNOWN",result["compilation"]["status"])
        self.assertEqual("UNKNOWN",result["runtime"]["status"])

        invalid=evaluate_lfo(context(),0x10000,20)
        self.assertEqual("UNKNOWN",invalid["mathematical_model"]["status"])
        self.assertEqual("UNKNOWN",invalid["compilation"]["status"])
        with self.assertRaises(ValueError):
            lfo_shape_word(0x4000,22)
        with self.assertRaises(ValueError):
            signed_word(True)

    def test_fun_signedness_overflow_and_documented_saturation_limits(self):
        positive=fun_saturating_word(0x7FFF,0x0001,1)
        self.assertEqual(32768,positive["exact_signed_result"])
        self.assertTrue(positive["signed16_overflow"])
        self.assertEqual(0x7FFF,positive["result_word"])

        negative=fun_saturating_word(0x8000,0xFFFF,1)
        self.assertEqual(-32769,negative["exact_signed_result"])
        self.assertTrue(negative["signed16_overflow"])
        self.assertEqual(0x8001,negative["result_word"])

        exact_minimum=fun_saturating_word(0x8000,0,1)
        self.assertFalse(exact_minimum["signed16_overflow"])
        self.assertEqual(0x8000,exact_minimum["result_word"])

        subtraction=fun_saturating_word(0x7FFF,0xFFFF,2)
        self.assertEqual("SUB",subtraction["operation"])
        self.assertEqual(0x7FFF,subtraction["result_word"])
        self.assertEqual(-1,signed_word(0xFFFF))
        self.assertEqual("0x8001",negative["overflow_limits"]["negative_word"])

    def test_exhaustive_single_operand_fun_signed_interpretation(self):
        for function_code in (1,2):
            for word in range(0x10000):
                result=fun_saturating_word(word,0,function_code)
                self.assertEqual(signed_word(word),result["bounded_signed_result"])
                self.assertEqual(word,result["result_word"])

    def test_fun_context_separates_static_operation_from_unknown_runtime(self):
        operation=observe_fun_operation(context(),1)
        self.assertEqual("observed_structural_operation",operation["status"])
        self.assertEqual("ADD.W",operation["operation"])

        result=evaluate_fun(context(),1,0x7FFF,1)
        self.assertEqual("bounded_static_math_model",result["mathematical_model"]["status"])
        self.assertEqual(0x7FFF,result["mathematical_model"]["result_word"])
        self.assertEqual("UNKNOWN",result["compilation"]["status"])
        self.assertEqual("UNKNOWN",result["runtime"]["status"])
        self.assertFalse(result["editing_authorized"])

        unknown=evaluate_fun(context("Piano & Strings"),1,0x7FFF,1)
        self.assertEqual("UNKNOWN",unknown["structural_operation"]["status"])
        self.assertEqual("UNKNOWN",unknown["mathematical_model"]["status"])

    def test_cli_json_returns_numbers_and_unknown_runtime(self):
        output=io.StringIO()
        with redirect_stdout(output):
            status=main([
                "lfo",
                "--program","Solar Lead",
                "--format",FACTORY_FORMAT,
                "--os","2.02",
                "--layer","1",
                "--phase-word","0x4000",
                "--shape","21",
            ])
        self.assertEqual(0,status)
        lfo=json.loads(output.getvalue())
        self.assertEqual(0x1FFF,lfo["mathematical_model"]["initial_word"])
        self.assertEqual("observed_context_match",lfo["compilation"]["status"])
        self.assertEqual("UNKNOWN",lfo["runtime"]["status"])

        output=io.StringIO()
        with redirect_stdout(output):
            status=main([
                "fun",
                "--program","Solar Lead",
                "--format",FACTORY_FORMAT,
                "--os","2.02",
                "--layer","1",
                "--function","2",
                "--a-word","0x8000",
                "--b-word","0x0001",
            ])
        self.assertEqual(0,status)
        fun=json.loads(output.getvalue())
        self.assertEqual("SUB",fun["mathematical_model"]["operation"])
        self.assertEqual(0x8001,fun["mathematical_model"]["result_word"])
        self.assertEqual("UNKNOWN",fun["runtime"]["status"])


if __name__=="__main__":
    unittest.main()
