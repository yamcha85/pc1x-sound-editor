import unittest
from copy import deepcopy

from tools.decode_pc1x_layer_firmware import _envelope, _keymap_selection, _pitch, _ranges
from tools.decode_pc1x_layer_firmware import _amplifier, _filter_coefficient, _filter_word
from tools.decode_pc1x_layer_firmware import _program_sources
from tools.decode_pc1x_layer_firmware import _modulated_filter
from tools.decode_pc1x_layer_firmware import _constant_sources
from tools.decode_pc1x_layer_firmware import _update_only_constants, _attach_phase_constant, _note_on_cell_offsets
from tools.decode_pc1x_layer_firmware import _source
from tools.decode_pc1x_layer_firmware import _attach_fun_update
from tools.decode_pc1x_layer_firmware import _modulation_source
from tools.decode_pc1x_layer_firmware import _attach_program_initial
from tools.decode_pc1x_layer_firmware import _shape_modulation
from tools.decode_pc1x_layer_firmware import _timbre_controls
from tools.decode_pc1x_layer_firmware import _expanded_blocks
from tools.decode_pc1x_layer_firmware import _velocity_curve, _factory_velocity_selector, PrimaryLayerDecoder
from tools.pc1x_discovery.pc1x_rom_loader import Record
from tools.decode_pc1x_lfo_firmware import LfoDecoder, _decode_fun, _decode_tag, _layers


class LfoDecoderTest(unittest.TestCase):
    def test_factory_only_rejects_unverified_image(self):
        with self.assertRaisesRegex(ValueError, "PC1X-153"):
            PrimaryLayerDecoder(b"wrong image", None)

    def test_factory_only_rejects_external_program(self):
        from contextlib import redirect_stderr
        from io import StringIO
        from unittest.mock import patch
        from tools.decode_pc1x_layer_firmware import main

        args = ["decoder", "1", "--factory-only", "--program-file", "external.syx"]
        errors = StringIO()
        with patch("sys.argv", args), redirect_stderr(errors), self.assertRaises(SystemExit):
            main()
        self.assertIn("--program-file requires provenance", errors.getvalue())

    def test_fun_gate_step_preserves_hysteresis_and_full_word_copy(self):
        reader = object.__new__(PrimaryLayerDecoder)
        cases = ((0, 20479, 0x12345678, 0x87654321, 0), (0, 20480, 0x87654321, 0x12345678, 1),
                 (0, -32768, 0x80000001, 0x7fff1234, 0), (0, 32767, 0x7fff5678, 0x8000abcd, 1),
                 (1, 12288, 0xffff1234, 0x0000abcd, 0), (1, 12289, 0x11112222, 0x33334444, 1),
                 (1, -32768, 0xaaaa5555, 0x5555aaaa, 0), (1, 32767, 0xdeadbeef, 0x12345678, 1))
        copies = {61: (False, True, False, True, False, False, False, False),
                  63: (False, True, False, True, True, True, True, True),
                  69: (True, True, True, True, True, False, True, False)}
        for code, flags in copies.items():
            layer = {"fun1": {"function_code": code}}
            for (state, a, raw_b, held, new_state), copied in zip(cases, flags):
                high_b = raw_b >> 16
                high_b = high_b - 65536 if high_b >= 32768 else high_b
                with self.subTest(code=code, state=state, a=a):
                    result = reader.simulate_fun_gate_step(layer, 1, state, a, high_b, raw_b & 0xffff, held)
                    self.assertEqual((new_state, copied, raw_b if copied else held),
                                     (result["new_state"], result["copied_second_input"], result["result_accumulator"]))
                    self.assertEqual("hypothetical", result["input_origin"])
                    self.assertEqual("unknown", result["runtime_value"])
        layer = {"fun1": {"function_code": 61}, "fun2": {"function_code": 1}}
        for number, state, a, b, low, held in ((0, 0, 0, 0, 0, 0), (1, True, 0, 0, 0, 0),
                                                (1, 2, 0, 0, 0, 0), (1, 0, True, 0, 0, 0),
                                                (1, 0, 32768, 0, 0, 0), (1, 0, 0, -32769, 0, 0),
                                                (1, 0, 0, 0, -1, 0), (1, 0, 0, 0, 65536, 0),
                                                (1, 0, 0, 0, True, 0), (1, 0, 0, 0, 0, -1),
                                                (1, 0, 0, 0, 0, 0x100000000), (2, 0, 0, 0, 0, 0)):
            with self.subTest(number=number, state=state, a=a, b=b, low=low, held=held), self.assertRaises(ValueError):
                reader.simulate_fun_gate_step(layer, number, state, a, b, low, held)

    def test_fun_update_selects_lowpass_and_quantizer_with_explicit_assumptions(self):
        class FakeQuantizer:
            def initial_high_word(self, a, b):
                self.args = (a, b)
                return -32768

        reader = object.__new__(PrimaryLayerDecoder)
        reader._fun20_simulator = FakeQuantizer()
        layer = {"fun1": {"function_code": 20}, "fun2": {"function_code": 22}}
        quantized = reader.simulate_fun_update(layer, 1, -1, 1, 0x12345678)
        self.assertEqual((-1, 1), reader._fun20_simulator.args)
        self.assertEqual((-32768, None, 0xffff0000),
                         (quantized["result_high_word_signed"], quantized["result_low_word"],
                          quantized["result_known_bits"]))
        self.assertEqual("update_equivalent_to_isolated_initial_handler", quantized["assumption"])
        lowpass = reader.simulate_fun_update(layer, 2, 16384, 16384, 0)
        self.assertEqual((8192, 0, 0xffffffff),
                         (lowpass["result_high_word_signed"], lowpass["result_low_word"],
                          lowpass["result_known_bits"]))
        self.assertEqual("unknown", lowpass["runtime_value"])
        for number, a, b, state in ((1, 32768, 0, 0), (1, 0, 0, -1),
                                    (2, True, 0, 0), (2, 0, 0, 0x100000000)):
            with self.subTest(number=number, a=a, b=b, state=state), self.assertRaises(ValueError):
                reader.simulate_fun_update(layer, number, a, b, state)

    def test_fun_update_replay_preserves_unknown_and_known_low_word(self):
        from tests.test_pc1x_cpu32_audit import BASE, fixture
        from tools.pc1x_discovery.pc1x_fun_update_simulator import FunUpdateSimulator

        with self.assertRaisesRegex(ValueError, "pinned"):
            FunUpdateSimulator(b"synthetic wrong image")
        simulator = object.__new__(FunUpdateSimulator)
        simulator._image = fixture({0: "205b3010 205bd050 680c6b06303c80016004303c7fff 484026c0",
                                    0x40: "205b3010 205bc1d0 d08026c0",
                                    0x80: "205b3010225b3211c1d3d0804840d041484026c0"})
        simulator._callbacks = {1: BASE, 9: BASE + 0x40, 55: BASE + 0x80}
        self.assertEqual((2, None, 0xffff0000), simulator.update(1, 1, 1, 0x12345678))
        self.assertEqual((0, 2, 0xffffffff), simulator.update(9, 1, 1, 0x12345678))
        self.assertEqual((1, 2, 0xffffffff), simulator.update(55, 1, 1, 0x00010000))
        for code, a, b, previous in ((5, 0, 0, 0), (1, True, 0, 0),
                                     (1, 32768, 0, 0), (1, 0, -32769, 0),
                                     (1, 0, 0, -1), (1, 0, 0, 0x100000000), (1, 0, 0, True)):
            with self.subTest(code=code, a=a, b=b, previous=previous), self.assertRaises(ValueError):
                simulator.update(code, a, b, previous)

    def test_fun_update_reader_uses_explicit_hypothetical_state(self):
        class FakeUpdater:
            def update(self, code, a, b, previous):
                self.args = (code, a, b, previous)
                return -1, None, 0xffff0000

        reader = object.__new__(PrimaryLayerDecoder)
        reader._fun_update_simulator = FakeUpdater()
        layer = {"fun1": {"function_code": 1}, "fun2": {"function_code": 61}}
        result = reader.simulate_fun_update(layer, 1, -1, 1, 0x12345678)
        self.assertEqual((1, -1, 1, 0x12345678), reader._fun_update_simulator.args)
        self.assertEqual((-1, None, 0xffff0000),
                         (result["result_high_word_signed"], result["result_low_word"], result["result_known_bits"]))
        self.assertEqual("hypothetical", result["input_origin"])
        self.assertEqual("unknown", result["runtime_value"])
        for number, a, b, previous in ((0, 0, 0, 0), (True, 0, 0, 0), (1, True, 0, 0),
                                       (1, 0, 32768, 0), (1, 0, 0, -1), (1, 0, 0, True),
                                       (2, 0, 0, 0)):
            with self.subTest(number=number, a=a, b=b, previous=previous), self.assertRaises(ValueError):
                reader.simulate_fun_update(layer, number, a, b, previous)

    def test_fun_none_update_is_conditional_and_does_not_infer_device_state(self):
        item = {"function_code": 70}
        _attach_fun_update(item)
        self.assertEqual({"result_longword": 0, "source_values_read": False,
                          "activation": "unknown", "routing": "unknown", "device_runtime": "unknown"},
                         item["update_if_called"])
        for item in ({}, {"status": "absent"}, {"function_code": 22}, {"function_code": True}):
            _attach_fun_update(item)
            self.assertNotIn("update_if_called", item)

    def test_fun22_step_preserves_accumulator_and_asymmetric_overflow(self):
        reader = object.__new__(PrimaryLayerDecoder)
        layer = {"fun1": {"function_code": 22}, "fun2": {"function_code": 1},
                 "fun3": {"status": "absent"}, "fun4": {"function_code": True}}
        cases = ((0, 0, 0, 0), (16384, 16384, 0, 0x20000000),
                 (32767, 32767, 0, 0x7ffe0002), (32767, -32768, 0x7fff0000, 0xfffe),
                 (32767, 32767, 0x80000000, 0xfffe0002), (-32768, 32767, 0, 0x80010000),
                 (-32768, -32768, 0xffff1234, 0x7ffe1234), (12345, -23456, 0x12345678, 0xe8d3ee10),
                 (1, -32768, 0, 0xffff0000), (1, -32768, 0x00010000, 2),
                 (1, 32767, 0, 0xfffe), (1, 32767, 0xffff0000, 0xfffffffe))
        for a, b, previous, expected in cases:
            with self.subTest(a=a, b=b, previous=previous):
                result = reader.simulate_fun22_step(layer, 1, a, b, previous)
                self.assertEqual(expected, result["result_accumulator"])
                self.assertEqual(expected, ((result["result_high_word_signed"] & 0xffff) << 16)
                                 | result["result_low_word"])
                self.assertEqual("hypothetical", result["input_origin"])
                self.assertEqual("unknown", result["runtime_value"])
                self.assertIsNone(result["frequency_hz"])
        for number, a, b, previous in ((0, 0, 0, 0), (5, 0, 0, 0), (True, 0, 0, 0),
                                       (1, True, 0, 0), (1, 32768, 0, 0),
                                       (1, 0, -32769, 0), (1, 0, 0, -1),
                                       (1, 0, 0, 0x100000000), (1, 0, 0, True),
                                       (2, 0, 0, 0), (3, 0, 0, 0), (4, 0, 0, 0)):
            with self.subTest(number=number, a=a, b=b, previous=previous), self.assertRaises(ValueError):
                reader.simulate_fun22_step(layer, number, a, b, previous)

    def test_fun20_dispatch_keeps_inputs_hypothetical_and_requires_pinned_image(self):
        from tools.pc1x_discovery.pc1x_fun20_simulator import Fun20Simulator

        with self.assertRaisesRegex(ValueError, "pinned"):
            Fun20Simulator(b"synthetic wrong image")

        class FakeQuantizer:
            def initial_high_word(self, a, b):
                self.args = (a, b)
                return -32768

        reader = object.__new__(PrimaryLayerDecoder)
        reader._fun20_simulator = FakeQuantizer()
        layer = {"fun1": {"function_code": 20}}
        result = reader.simulate_fun_initial(layer, 1, -2048, 32767)
        self.assertEqual((-2048, 32767), reader._fun20_simulator.args)
        self.assertEqual(-32768, result["initial_high_word_signed"])
        self.assertIsNone(result["initial_low_word"])
        self.assertEqual("hypothetical", result["input_origin"])
        self.assertEqual("unknown", result["runtime_value"])
        for a, b in ((True, 0), (32768, 0), (-32769, 0), (0, 32768)):
            with self.subTest(a=a, b=b), self.assertRaises(ValueError):
                reader.simulate_fun_initial(layer, 1, a, b)
        with self.assertRaises(ValueError):
            reader.simulate_fun20_initial({"fun1": {"function_code": 1}}, 1, 0, 0)
        with self.assertRaises(ValueError):
            reader.simulate_fun_initial(layer, 1, 0, 0, 0)

    def test_fun_nonlinear_initial_and_explicit_longword_input(self):
        reader = object.__new__(PrimaryLayerDecoder)
        layer = {"fun1": {"function_code": 31}, "fun2": {"function_code": 32},
                 "fun3": {"function_code": 68}, "fun4": {"function_code": 55}}
        pairs = ((0, 0), (1, 0), (-1, 0), (32767, -32768), (-32768, 32767),
                 (32767, 32767), (-32768, -32768), (16384, 8192))
        expected = ((0, 0x3fff0, 0xfffc0008, 0xfffc0008, 0xfffc0008, 0xfff80020, 0, 0x5ffd0000),
                    (0x7ffe0000, 0x7ffdfff0, 0x7ffe0000, 0x7ffe0000, 0x7ffe0000,
                     0x7ffdfff0, 0x7ffe0000, 0xa0000000))
        for number, values in enumerate(expected, 1):
            for (a, b), want in zip(pairs, values):
                with self.subTest(number=number, a=a, b=b):
                    result = reader.simulate_fun_initial(layer, number, a, b)
                    raw = ((result["initial_high_word_signed"] & 0xffff) << 16) | result["initial_low_word"]
                    self.assertEqual(want, raw)
        for a, b, high, low in ((0, 0, 0, 0), (8191, 0, 0, 0), (8192, 0, 0, None),
                                (8193, 0, 1, None), (20000, 0, 11808, None),
                                (32767, -32768, 24575, None), (-32768, 32767, 0, 0),
                                (32767, 32767, 0, 0)):
            with self.subTest(a=a, b=b):
                result = reader.simulate_fun_initial(layer, 3, a, b)
                self.assertEqual((high, low), (result["initial_high_word_signed"], result["initial_low_word"]))
        for raw in (0, 1, 0xffff, 0xffff0000, 0x80000000, 0x7fffffff, 0xffffffff, 0x12345678):
            b = raw >> 16
            b = b - 65536 if b >= 32768 else b
            result = reader.simulate_fun_initial(layer, 4, 0, b, raw & 0xffff)
            self.assertEqual(raw, ((result["initial_high_word_signed"] & 0xffff) << 16)
                             | result["initial_low_word"])
            self.assertEqual("hypothetical", result["input_origin"])
        for low in (None, -1, 65536, True):
            with self.subTest(low=low), self.assertRaises(ValueError):
                reader.simulate_fun_initial(layer, 4, 0, 0, low)
        with self.assertRaises(ValueError):
            reader.simulate_fun_initial(layer, 1, 0, 0, 0)
        with self.assertRaises(ValueError):
            reader.simulate_fun_initial(layer, 4, 0, 32768, 0)
        with self.assertRaises(ValueError):
            reader.simulate_fun_nonlinear_initial({"fun1": {"function_code": 1}}, 1, 0, 0)

    def test_fun_remaining_initial_preserves_division_wrap_and_thresholds(self):
        reader = object.__new__(PrimaryLayerDecoder)
        arithmetic = ((0, 0), (1, 0), (-1, 0), (1, 1), (-1, -1),
                      (32767, 32767), (-32768, -32768), (32767, -32768))
        thresholds = ((0, 0), (16383, 16384), (16384, 16383), (16384, 16384),
                      (-32768, 32767), (32767, -32768), (32767, 32767), (-1, -1))
        expected = {
            6: (0, 1, 0xffff, 0x10000, 0xffff0000, 0x7fff0000, 0x80000000, 0xd5550000),
            39: (0, 0, 0, 0x10, 0x10, 0xfff00010, 0, 0x80000),
            42: (0, 32767, 32767, 32767, 32767, 32767, 32767, 0),
            63: (0, 0, 16383, 16384, 0, -32768, 32767, 0),
            69: (0, 16384, 0, 0, 32767, 0, 0, -1),
        }
        for code, values in expected.items():
            layer = {"fun1": {"function_code": code}}
            for (a, b), want in zip(arithmetic if code in (6, 39) else thresholds, values):
                with self.subTest(code=code, a=a, b=b):
                    result = reader.simulate_fun_initial(layer, 1, a, b)
                    high, low = result["initial_high_word_signed"], result["initial_low_word"]
                    self.assertEqual(want, ((high & 0xffff) << 16 | low) if code in (6, 39) else high)
                    if code == 42:
                        self.assertEqual(0, low)
                    elif code in (63, 69):
                        pass_b = a >= 16384 if code == 63 else a < 16384
                        self.assertEqual(None if pass_b else 0, low)
                    self.assertEqual("hypothetical", result["input_origin"])
                    self.assertEqual("unknown", result["later_behavior"])
        for number, a, b in ((0, 0, 0), (5, 0, 0), (True, 0, 0), (1, True, 0),
                             (1, 32768, 0), (1, -32769, 0), (1, 0, 32768)):
            with self.subTest(number=number, a=a, b=b), self.assertRaises(ValueError):
                reader.simulate_fun_initial({"fun1": {"function_code": 6}}, number, a, b)
        with self.assertRaises(ValueError):
            reader.simulate_fun_remaining_initial({"fun1": {"function_code": 1}}, 1, 0, 0)
        with self.assertRaises(ValueError):
            reader.simulate_fun_remaining_initial({"fun1": {"status": "absent"}}, 1, 0, 0)

    def test_fun_comparisons_use_signed_words_and_known_low_word_only_when_proven(self):
        reader = object.__new__(PrimaryLayerDecoder)
        layer = {f"fun{i}": {"function_code": code} for i, code in enumerate((18, 37, 41, 43), 1)}
        pairs = ((0, 0), (1, 1), (-1, 1), (16383, 16384), (16384, 16384),
                 (-32768, 32767), (32767, -32768), (32767, 32767))
        expected = ((0, 1, -1, 16383, 16384, -32768, -32768, 32767),
                    (0, 0, -2, 32767, 0, -1, -1, 0),
                    (0, 0, 0, 0, 32767, 0, 0, 32767),
                    (32767, 32767, 32767, 32767, 32767, 32767, 0, 32767))
        for number, values in enumerate(expected, 1):
            for (a, b), want in zip(pairs, values):
                with self.subTest(number=number, a=a, b=b):
                    result = reader.simulate_fun_initial(layer, number, a, b)
                    self.assertEqual(want, result["initial_high_word_signed"])
                    self.assertEqual(None if number in (1, 2) else 0, result["initial_low_word"])
                    self.assertEqual("hypothetical", result["input_origin"])
                    self.assertEqual("unknown", result["runtime_value"])
        for number, a, b in ((0, 0, 0), (5, 0, 0), (True, 0, 0), (1, True, 0),
                             (1, 32768, 0), (1, -32769, 0), (1, 0, 32768)):
            with self.subTest(number=number, a=a, b=b), self.assertRaises(ValueError):
                reader.simulate_fun_initial(layer, number, a, b)
        with self.assertRaises(ValueError):
            reader.simulate_fun_comparison_initial({"fun1": {"function_code": 1}}, 1, 0, 0)
        with self.assertRaises(ValueError):
            reader.simulate_fun_comparison_initial({"fun1": {"status": "absent"}}, 1, 0, 0)

    def test_fun_initial_selects_only_verified_handler_and_preserves_its_output(self):
        reader = object.__new__(PrimaryLayerDecoder)
        methods = {1: reader.simulate_fun1_initial,
                   2: reader.simulate_fun_arithmetic_initial, 3: reader.simulate_fun_arithmetic_initial,
                   4: reader.simulate_fun_arithmetic_initial, 9: reader.simulate_fun9_initial,
                   61: reader.simulate_fun61_initial, 22: reader.simulate_fun_initial_extra,
                   64: reader.simulate_fun_initial_extra, 70: reader.simulate_fun_initial_extra}
        for code, method in methods.items():
            with self.subTest(code=code):
                layer = {"fun1": {"function_code": code}}
                self.assertEqual(method(layer, 1, -1, 1), reader.simulate_fun_initial(layer, 1, -1, 1))
                with self.assertRaises(ValueError):
                    reader.simulate_fun_initial(layer, 1, 32768, 0)
        for layer in ({}, {"fun1": None}, {"fun1": {"function_code": True}},
                      {"fun1": {"function_code": 5}}):
            with self.subTest(layer=layer), self.assertRaises(ValueError):
                reader.simulate_fun_initial(layer, 1, 0, 0)
        for number in (0, 5, True):
            with self.subTest(number=number), self.assertRaises(ValueError):
                reader.simulate_fun_initial({"fun1": {"function_code": 1}}, number, 0, 0)

    def test_fun_initial_extra_distinguishes_zeroed_and_unknown_low_word(self):
        reader = object.__new__(PrimaryLayerDecoder)
        layer = {"fun1": {"function_code": 64}, "fun2": {"function_code": 22},
                 "fun3": {"function_code": 70}, "fun4": {"function_code": True}}
        for a, b, high, low in ((0, 0, 0, None), (0, -1, 1, None), (-1, 0, 0, 0),
                                (32767, 0, 32767, None), (-32768, 0, 0, 0),
                                (32767, -32768, 32767, None), (-32768, 32767, 0, 0),
                                (10000, -20000, 30000, None)):
            with self.subTest(a=a, b=b):
                result = reader.simulate_fun_initial_extra(layer, 1, a, b)
                self.assertEqual((high, low), (result["initial_high_word_signed"], result["initial_low_word"]))
                self.assertEqual("hypothetical", result["input_origin"])
                self.assertEqual("unknown", result["later_behavior"])
        for number in (2, 3):
            result = reader.simulate_fun_initial_extra(layer, number, 32767, -32768)
            self.assertEqual((0, 0), (result["initial_high_word_signed"], result["initial_low_word"]))
        for number, a, b in ((0, 0, 0), (5, 0, 0), (True, 0, 0), (1, True, 0),
                             (1, 32768, 0), (1, -32769, 0), (1, 0, 32768), (4, 0, 0)):
            with self.subTest(number=number, a=a, b=b), self.assertRaises(ValueError):
                reader.simulate_fun_initial_extra(layer, number, a, b)
        with self.assertRaises(ValueError):
            reader.simulate_fun_initial_extra({"fun1": {"function_code": 1}}, 1, 0, 0)
        with self.assertRaises(ValueError):
            reader.simulate_fun_initial_extra({"fun1": {"status": "absent"}}, 1, 0, 0)

    def test_fun_arithmetic_simulation_keeps_signed_shift_and_overflow(self):
        reader = object.__new__(PrimaryLayerDecoder)
        layer = {"fun1": {"function_code": 2}, "fun2": {"function_code": 3},
                 "fun3": {"function_code": 4}, "fun4": {"function_code": True}}
        pairs = ((0, 0), (1, 1), (-1, -1), (32767, -1), (-32768, 1),
                 (-32768, 0), (32767, 32767), (-32768, -32768))
        expected = ((0, 0, 0, 32767, -32767, -32768, 0, 0),
                    (0, 0, -2, 16382, -16384, -16384, 32766, -32768),
                    (0, 1, -2, 16382, -16383, -16384, 32767, -32767))
        for number, values in enumerate(expected, 1):
            for (a, b), want in zip(pairs, values):
                with self.subTest(number=number, a=a, b=b):
                    result = reader.simulate_fun_arithmetic_initial(layer, number, a, b)
                    self.assertEqual(want, result["initial_high_word_signed"])
                    self.assertEqual("hypothetical", result["input_origin"])
                    self.assertEqual("unknown", result["runtime_value"])
                    self.assertIsNone(result["initial_low_word"])
        for number, a, b in ((0, 0, 0), (5, 0, 0), (True, 0, 0), (1, True, 0),
                             (1, 32768, 0), (1, -32769, 0), (1, 0, 32768), (4, 0, 0)):
            with self.subTest(number=number, a=a, b=b), self.assertRaises(ValueError):
                reader.simulate_fun_arithmetic_initial(layer, number, a, b)
        with self.assertRaises(ValueError):
            reader.simulate_fun_arithmetic_initial({"fun1": {"function_code": 1}}, 1, 0, 0)
        with self.assertRaises(ValueError):
            reader.simulate_fun_arithmetic_initial({"fun1": {"status": "absent"}}, 1, 0, 0)

    def test_fun9_simulation_wraps_signed_product_and_preserves_both_words(self):
        reader = object.__new__(PrimaryLayerDecoder)
        layer = {"fun1": {"function_code": 9}, "fun2": {"function_code": 1},
                 "fun3": {"status": "absent"}, "fun4": {"function_code": True}}
        for a, b, raw in ((0, 0, 0), (32767, 32767, 0x7ffe0002),
                          (32767, -32768, 0x80010000), (-32768, -32768, 0x80000000),
                          (-1, 1, 0xfffffffe), (-16384, 16384, 0xe0000000),
                          (16384, 16384, 0x20000000), (12345, -23456, 0xdd7b32c0)):
            with self.subTest(a=a, b=b):
                result = reader.simulate_fun9_initial(layer, 1, a, b)
                self.assertEqual(raw, ((result["initial_high_word_signed"] & 0xffff) << 16)
                                 | result["initial_low_word"])
                self.assertEqual("hypothetical", result["input_origin"])
                self.assertEqual("unknown", result["runtime_value"])
        for number, a, b in ((0, 0, 0), (5, 0, 0), (True, 0, 0), (1, True, 0),
                             (1, 32768, 0), (1, -32769, 0), (1, 0, 32768),
                             (2, 0, 0), (3, 0, 0), (4, 0, 0)):
            with self.subTest(number=number, a=a, b=b), self.assertRaises(ValueError):
                reader.simulate_fun9_initial(layer, number, a, b)

    def test_fun1_simulation_respects_asymmetric_overflow_and_unknowns(self):
        reader = object.__new__(PrimaryLayerDecoder)
        layer = {"fun1": {"function_code": 1}, "fun2": {"function_code": 61},
                 "fun3": {"status": "absent"}, "fun4": {"function_code": True}}
        for a, b, expected in ((4660, 0, 4660), (4660, -1705, 2955),
                               (32767, 1, 32767), (-32768, -1, -32767),
                               (-32768, 0, -32768), (-32767, 0, -32767),
                               (32767, 0, 32767), (10000, -20000, -10000)):
            with self.subTest(a=a, b=b):
                result = reader.simulate_fun1_initial(layer, 1, a, b)
                self.assertEqual(expected, result["initial_high_word_signed"])
                self.assertEqual("hypothetical", result["input_origin"])
                self.assertEqual("unknown", result["runtime_value"])
                self.assertIsNone(result["initial_low_word"])
        for number, a, b in ((0, 0, 0), (5, 0, 0), (True, 0, 0), (1, True, 0),
                             (1, 32768, 0), (1, -32769, 0), (1, 0, 32768),
                             (2, 0, 0), (3, 0, 0), (4, 0, 0)):
            with self.subTest(number=number, a=a, b=b), self.assertRaises(ValueError):
                reader.simulate_fun1_initial(layer, number, a, b)

    def test_controller_note_on_path_keeps_cross_event_assumptions_explicit(self):
        for code, offset in ((66, 166), (67, 168)):
            source = _source(code)
            self.assertEqual("unknown", source["meaning"])
            self.assertEqual({"dispatcher_controller": code, "cell_offset": offset,
                              "same_channel": "required_not_verified",
                              "retention_between_events": "unverified",
                              "physical_origin": "unknown", "runtime_value": "unknown"},
                             source["controller_note_on_path"])
        for code in (65, 68):
            self.assertNotIn("controller_note_on_path", _source(code))

    def test_fun61_step_simulation_uses_hysteresis_and_keeps_unknown_low_word(self):
        reader = object.__new__(PrimaryLayerDecoder)
        layer = {"fun1": {"function_code": 61}, "fun2": {"status": "absent"}}
        cases = ((0, 20479, 10, 7, 0, False, 7), (0, 20480, 10, 7, 1, True, 10),
                 (1, 12288, 10, 7, 0, False, 7), (1, 12289, 10, 7, 1, False, 7),
                 (0, 20479, 20480, 7, 0, False, 7), (0, 20480, 20479, 7, 1, True, 20479))
        for state,a,b,held,new,copied,word in cases:
            result = reader.simulate_fun61_step(layer, 1, state, a, b, held)
            self.assertEqual((new, copied, word),
                             (result["new_state"], result["copied_second_input"], result["result_high_word_signed"]))
            self.assertIsNone(result["result_low_word"])
            self.assertEqual("unknown", result["runtime_value"])
        for num,state,a,b,held in ((1, 2, 0, 0, 0), (1, True, 0, 0, 0),
                                    (2, 0, 0, 0, 0), (1, 0, -32769, 0, 0), (1, 0, 0, 0, 32768)):
            with self.assertRaises(ValueError):
                reader.simulate_fun61_step(layer, num, state, a, b, held)

    def test_fun61_initial_simulation_is_bounded_and_conditional(self):
        reader = object.__new__(PrimaryLayerDecoder)
        layer = {"fun1": {"function_code": 61}, "fun2": {"status": "absent"},
                 "fun3": {"function_code": 1}}
        for a,b,expected in ((16383, 100, 0), (16384, 100, 100),
                             (-32768, -1, 0), (32767, -32768, -32768)):
            result = reader.simulate_fun61_initial(layer, 1, a, b)
            self.assertEqual(expected, result["initial_high_word_signed"])
            self.assertIsNone(result["initial_low_word"])
            self.assertEqual("unknown", result["branch_activation"])
        for number,a,b in ((0, 0, 0), (5, 0, 0), (2, 0, 0), (3, 0, 0),
                           (1, -32769, 0), (1, 0, 32768), (1, True, 0)):
            with self.assertRaises(ValueError):
                reader.simulate_fun61_initial(layer, number, a, b)

    def test_note_on_cells_require_verified_slot_shape(self):
        data = bytearray(177350)
        pos = 175302 + 8*96
        data[pos:pos+8] = bytes.fromhex("41ec00944e754e71")
        offsets = _note_on_cell_offsets(data, (96, 97))
        self.assertEqual({96: 148}, offsets)
        source = _source(96)
        _attach_phase_constant(source, {96: 0}, offsets)
        self.assertEqual({"base": "a4_at_source_call", "offset": 148,
                          "object_identity": "unknown", "writer": "unknown"},
                         source["phase_constant"]["note_on_cell"])
        self.assertIsNone(source["phase_constant"]["note_on_word"])
        data[pos+7] = 0
        self.assertEqual({}, _note_on_cell_offsets(data, (96,)))

    def test_update_only_constant_does_not_claim_note_on_value(self):
        data = bytearray(177350)
        literal = bytes.fromhex("41fa00044e750000")
        data[173254+8*96:173254+8*97] = literal
        data[173254+8:173254+16] = literal
        data[175302+8:175302+16] = literal
        values = _update_only_constants(data)
        self.assertEqual({96: 0}, values)
        source = _source(96)
        _attach_phase_constant(source, values)
        self.assertEqual("unknown", source["meaning"])
        self.assertEqual({"update_word": 0, "note_on_word": None,
                          "note_on_status": "not_resolved_by_literal_check"}, source["phase_constant"])
        source = _source(1)
        _attach_phase_constant(source, values)
        self.assertNotIn("phase_constant", source)

    def test_program_override_comparison_tracks_only_referenced_sources(self):
        reader = object.__new__(PrimaryLayerDecoder)
        reader.source_table = list(range(128))
        group = {"source1": {"code": 10}, "depth_source": {"code": 6}, "source2": {"code": 13}}
        layer = {
            "program_sources": {"words_without_external_override": {"10": 1, "11": 2, "12": 3, "13": 4}},
            "pitch": deepcopy(group), "amplifier": {k: {"code": 0} for k in group},
            "dsp_candidates": {"filter_modulation": None, "shape_modulation": None},
            "lfo1": {"source_detail": {"code": 11}}, "lfo2": {"status": "absent"},
            "fun1": {"input_details": [{"code": 12}, {"code": 1}]},
        }
        before = deepcopy(layer)
        result = reader.compare_program_overrides(layer, 0, 127)
        references = result["source_references"]
        self.assertEqual(["pitch.source1", "pitch.source2", "lfo1.source_detail", "fun1.input_details[0]"],
                         [item["path"] for item in references])
        self.assertEqual([127, 127, 0, 0], [item["hypothetical_word"] for item in references])
        self.assertTrue(all(item["branch_activation"] == "unknown" for item in references))
        self.assertEqual(before, layer)

    def test_program_override_simulation_is_explicit_and_bounded(self):
        reader = object.__new__(PrimaryLayerDecoder)
        reader.source_table = list(range(-64, 64))
        result = reader.simulate_program_overrides(0, 127)
        self.assertEqual({"10": 63, "11": -64, "12": -64, "13": 63}, result["source_words"])
        self.assertEqual("override_flag_active_with_explicit_values", result["assumption"])
        self.assertEqual("unknown", result["runtime_value"])
        for a,b in ((-1, 0), (0, 128), (True, 1), (1.0, 1)):
            with self.assertRaises(ValueError):
                reader.simulate_program_overrides(a,b)

    def test_program_initial_words_are_conditional_and_scoped(self):
        words = {"10": -10, "11": 10, "12": -20, "13": 20}
        for code in (10, 11, 12, 13):
            source = _source(code)
            _attach_program_initial(source, words)
            self.assertEqual({"word": words[str(code)], "condition": "without_external_override",
                              "runtime_value": "unknown"}, source["program_initial"])
        source = _source(9)
        _attach_program_initial(source, words)
        self.assertNotIn("program_initial", source)

    def test_modulation_source_keeps_evidence_and_unknown_values_distinct(self):
        self.assertEqual({"code": 13, "compiled_selector": 104, "meaning": "unknown",
                          "controller_cell": 13}, _modulation_source(13, {}))
        self.assertEqual({"code": 7, "compiled_selector": 56, "meaning": "unknown"},
                         _modulation_source(7, {}))
        self.assertEqual({"code": 112, "compiled_selector": 896, "meaning": "constant",
                          "constant_word": 123}, _modulation_source(112, {112: 123}))
        self.assertEqual("constant_zero", _modulation_source(0, {0: 0})["meaning"])

    def test_factory_velocity_selector_checks_context_and_bounds(self):
        data = bytearray(16)
        data[4:6] = (4).to_bytes(2, "big")
        data[12:14] = (1).to_bytes(2, "big")
        record = Record(0, 16, 100, 16)
        self.assertEqual(1, _factory_velocity_selector(data, [record], {1}))
        for records, curves in (([], {1}), ([record, record], {1}), ([record], {2})):
            with self.assertRaises(ValueError):
                _factory_velocity_selector(data, records, curves)
        data[4:6] = (20).to_bytes(2, "big")
        with self.assertRaises(ValueError):
            _factory_velocity_selector(data, [record], {1})

    def test_factory_velocity_simulation_does_not_assert_active_state(self):
        reader = object.__new__(PrimaryLayerDecoder)
        reader.factory_velocity_curve = 1
        reader.velocity_curves = {1: list(range(128))}
        limits = {"velocity_class": [2, 5]}
        zero = reader.simulate_factory_velocity(limits, 0)
        self.assertIsNone(zero["passes_velocity_class_check"])
        result = reader.simulate_factory_velocity(limits, 64)
        self.assertEqual(4, result["velocity_class"])
        self.assertTrue(result["passes_velocity_class_check"])
        self.assertEqual("unknown", result["active_on_device"])
        self.assertEqual("factory_configuration_simulation_only", result["curve_selection"])

    def test_velocity_curve_simulation_and_zero_branch(self):
        curve = _velocity_curve([16, 32, 48, 64, 80, 96, 112, 127])
        self.assertEqual([0, 1, 15, 31, 63, 111, 127],
                         [curve[i] for i in (0, 1, 16, 32, 64, 112, 127)])
        reader = object.__new__(PrimaryLayerDecoder)
        reader.velocity_curves = {1: curve}
        limits = {"velocity_class": [2, 5]}
        self.assertIsNone(reader.simulate_velocity(limits, 1, 0)["passes_velocity_class_check"])
        self.assertTrue(reader.simulate_velocity(limits, 1, 64)["passes_velocity_class_check"])
        self.assertFalse(reader.simulate_velocity(limits, 1, 127)["passes_velocity_class_check"])
        for curve_id, value in ((2, 64), (1, -1), (1, 128)):
            with self.assertRaises(ValueError):
                reader.simulate_velocity(limits, curve_id, value)
        with self.assertRaises(ValueError):
            _velocity_curve([16] * 8)

    def test_controller_cell_excludes_unresolved_special_branches(self):
        for code in (1, 2, 3, 4, 9, 12, 13, 29, 31):
            self.assertEqual(code, _source(code)["controller_cell"])
        for code in (0, 5, 6, 7, 8, 10, 11, 32, 127):
            self.assertNotIn("controller_cell", _source(code))
        self.assertEqual({"scope": "direct_branch_only", "source_cell_offset": 110, "controller_codes": [6, 38],
                          "state_byte_a4_0x30_excluded": [3, 12],
                          "controller_38_uses_previous_cell": True,
                          "other_paths": "unresolved",
                          "runtime_value": "unknown"}, _source(6)["conditional_controller_update"])
        for code in (5, 7, 8, 10, 11):
            self.assertNotIn("conditional_controller_update", _source(code))

    def test_shape_signed_depth_and_selector_order(self):
        table = list(range(-128, 128))
        block = bytearray([81, 19, 236, 0, 255, 254, 13, 253, 0, 128, 127, 112, 0, 0, 0, 255])
        result = _shape_modulation(block, table)
        self.assertEqual(-1, result["tracking_word"])
        self.assertEqual(65280, result["tracking_aux_word"])
        self.assertEqual(-2, result["velocity_word"])
        self.assertEqual(-3, result["source1_depth_word"])
        self.assertEqual([-128, 127], result["depth_words"])
        self.assertEqual(255, result["depth_difference_word"])
        self.assertEqual(896, result["source2"]["compiled_selector"])

    def test_expanded_layer_geometry_and_empty_modulation(self):
        body = bytearray(1218)
        body[0], body[40] = 8, 65
        start = 290 + 232
        body[start+2:start+4] = bytes([12, 108])
        for pos, tag in zip((38, 42, 46, 54, 62, 66, 70, 102, 150, 182, 198, 214),
                            (24, 25, 20, 21, 26, 27, 32, 33, 64, 80, 81, 82)):
            body[start+pos] = tag
        tags, empty = _expanded_blocks(body, 2)
        self.assertEqual([12, 108], _ranges(tags[9])["note"])
        self.assertEqual([24, 25, 20, 21, 26, 27], empty)
        self.assertNotIn(21, tags)
        for layer in (0, 1, 5):
            with self.assertRaises(ValueError):
                _expanded_blocks(body, layer)

    def test_timbre_controls_keep_skipped_codes_and_controller_order(self):
        block = bytes([8]) + bytes(8) + bytes([127, 128, 9, 12, 29, 1, 2])
        result = _timbre_controls(block, list(range(128)))
        self.assertEqual(127, result["6"]["word_if_initialized"])
        self.assertEqual({"code": 128, "word_if_initialized": None}, result["13"])
        self.assertEqual(1, result["1"]["word_if_initialized"])

    def test_constant_source_requires_matching_note_on_and_update(self):
        image = bytearray(177350)
        for base in (173254, 175302):
            image[base:base+8] = bytes.fromhex("41fa00044e758001")
            image[base+8:base+16] = bytes.fromhex("41fa00044e757fff")
        image[175317] = 0
        self.assertEqual({0: -32767}, _constant_sources(image))

    def test_filter_depth_needs_second_signal(self):
        params = {"tracking_words": [0, 5000], "depth_words": [0, 7200],
                  "depth_difference_word": 7200, "source1_depth_word": -1700}
        self.assertEqual(-1200, _modulated_filter(-1200, params, [0, 0, 0, 16384, 0]))
        self.assertEqual(600, _modulated_filter(-1200, params, [0, 0, 0, 16384, 16384]))
        self.assertEqual(-3000, _modulated_filter(-1200, params, [0, 0, 0, 16384, -16384]))
        with self.assertRaises(ValueError):
            _modulated_filter(-1200, params, [0, 0, 0, 0, 32768])

    def test_program_sources_direct_and_inverse_endpoints(self):
        controls = bytearray(32)
        controls[0], controls[10] = 65, 127
        result = _program_sources(controls, list(range(128)))
        self.assertEqual({"10": 127, "11": 0, "12": 0, "13": 127},
                         result["words_without_external_override"])
        controls[6] = 128
        with self.assertRaises(ValueError):
            _program_sources(controls, list(range(128)))

    def test_amplifier_skips_adjacent_byte_and_preserves_signed_depth(self):
        block = bytearray([82, 1, 254, 0, 255, 5, 13, 251, 0, 2, 255, 112, 0, 0, 0, 0])
        result = _amplifier(block)
        self.assertEqual(-400, result["base_word"])
        self.assertEqual([-4, 1000], result["tracking_words"])
        self.assertEqual(-600, result["depth_difference_word"])
        self.assertEqual(104, result["source1"]["compiled_selector"])
        block[3] = 255
        self.assertEqual(result, _amplifier(block))
        block[1] = 2
        with self.assertRaises(ValueError):
            _amplifier(block)

    def test_filter_interpolation_rounds_signed_halves_and_clamps(self):
        table = list(range(256))
        self.assertEqual(17, _filter_coefficient(-3121, table, 7370))
        self.assertEqual(-17, _filter_coefficient(-3121, [-x for x in table], 7370))
        for limit in (7370, 7846):
            for edge, outside in ((-3137, -9000), (limit, 9000)):
                self.assertEqual(_filter_coefficient(edge, table, limit),
                                 _filter_coefficient(outside, table, limit))

    def test_filter_word_requires_matching_context_and_signed_bytes(self):
        block = bytes([80, 2, 244, 255])
        self.assertEqual(-1201, _filter_word(1, block))
        self.assertIsNone(_filter_word(2, block))
        self.assertIsNone(_filter_word(1, bytes([80, 3, 244, 255])))

    def test_keymap_selection_uses_header_flag_and_voice_order(self):
        header = bytearray(16)
        header[7] = 32
        keymaps = {
            "primary": {"id": 174, "resource_name": "A"},
            "secondary": {"id": 399, "resource_name": None},
        }
        self.assertEqual([174], _keymap_selection(header, keymaps)["voice_keymap_ids"])
        header[9] = 32
        with self.assertRaises(ValueError):
            _keymap_selection(header, keymaps)
        keymaps["secondary"]["resource_name"] = "B"
        self.assertEqual([399, 174], _keymap_selection(header, keymaps)["voice_keymap_ids"])

    def test_envelope_zero_time_replacements_and_skipped_path(self):
        raw = bytes([33, 0, 10, 4, 20, 0, 30, 0, 40, 5, 50, 0, 60, 0, 0, 1])
        control = bytearray(16)
        times = [0] * 5 + [1200]
        levels = list(range(101))
        alternate = [-4800, -3600, -2400, -1200, 0]
        segments = _envelope(control, raw, levels, times, alternate)["segments"]
        self.assertEqual([10, 10, 10, 40, 100, 100, 0],
                         [s["compiled_level_code"] for s in segments])
        self.assertEqual("alternate_lookup", segments[0]["time_path"])
        self.assertEqual(0, segments[0]["time_word"])
        self.assertEqual(1200, segments[3]["time_word"])
        control[2] = 1
        skipped = _envelope(control, raw, levels, times, alternate)["segments"]
        self.assertTrue(all(s["level_word"] is None and s["time_word"] is None for s in skipped))

    def test_layer_limits_use_packed_byte_before_flags(self):
        header = bytes([9, 0, 0, 0, 12, 108, 18, 255])
        self.assertEqual({"note": [12, 108], "velocity_class": [2, 5],
                          "velocity_after_mapping_7bit": {
                              "class_interval": [32, 95],
                              "traced_note_on_interval": [32, 95],
                              "input_mapping": "unknown"}}, _ranges(header))
        for cls in range(8):
            packed = (cls << 3) | ((~cls) & 7)
            mapped = _ranges(header[:6] + bytes([packed, 0]))["velocity_after_mapping_7bit"]
            self.assertEqual([cls * 16, cls * 16 + 15], mapped["class_interval"])
            self.assertEqual([max(1, cls * 16), cls * 16 + 15], mapped["traced_note_on_interval"])
        with self.assertRaises(ValueError):
            _ranges(header[:6] + bytes([63, 0]))

    def test_pitch_uses_signed_indices_and_keeps_source_codes_unsigned(self):
        block = bytes(18) + bytes([255, 254, 0, 0, 255, 128, 0, 127, 255, 112])
        result = _pitch(block, {-128: -13, 127: 4, -1: -9})
        self.assertEqual(-102, result["base_word"])
        self.assertEqual(-13, result["source1_depth_word"])
        self.assertEqual(-13, result["depth_difference_word"])
        self.assertEqual(2040, result["source1"]["compiled_selector"])
        self.assertEqual("constant_zero", result["depth_source"]["meaning"])

    def test_fun_blocks_are_layer_scoped(self):
        block = bytes([24, 1, 2, 255])
        header = bytes([9]) + bytes(15)
        record = bytes(5) + bytes([2]) + block + header + block + header + bytes(1)
        self.assertEqual([{9: header, 24: block}, {9: header}], _layers(record, {9: 16, 24: 4}))
        with self.assertRaises(ValueError):
            _layers(record[:-1] + block + block + bytes(1), {9: 16, 24: 4})

    def test_fun_selectors_preserve_input_order_and_branch(self):
        for tag in range(24, 28):
            raw = bytes([tag, 1, 2, 255])
            result = _decode_fun(raw, {1: "Example"})
            self.assertEqual("conditional" if tag % 2 else "static", result["status"])
            self.assertEqual([2, 255], result["input_codes"])
            self.assertEqual([16, 2040], result["compiled_selectors"])
            with self.assertRaises(ValueError):
                _decode_fun(raw, {})
        self.assertEqual({"status": "absent"}, _decode_fun(None, {}))

    def test_program_prefix_cannot_be_counted_as_a_layer(self):
        prefix = bytes([21]) + bytes(7)
        layer = bytes([9]) + bytes(15)
        record = bytes(5) + bytes([2]) + prefix + layer + prefix + layer + bytes(1)
        self.assertEqual([{9: layer, 21: prefix}, {9: layer}], _layers(record, {9: 16, 21: 8}))

    def test_conditional_and_static_results(self):
        for tag, status in [(20, "static"), (21, "conditional")]:
            raw = bytes([tag, 0, 0, 0, 1, 3, 4, 0])
            result = _decode_tag(raw, {4: "Example"}, [-100, -90])
            self.assertEqual(status, result["status"])
            self.assertEqual(49152, result["phase_word"])
            self.assertEqual(11, result["compiled_difference_word"])
            self.assertIsNone(result["frequency_hz"])
            reversed_pair = bytes([tag, 0, 0, 1, 0, 3, 4, 0])
            result = _decode_tag(reversed_pair, {4: "Example"}, [-100, -90])
            self.assertEqual(65526, result["compiled_difference_word"])
        self.assertEqual({"status": "absent"}, _decode_tag(None, {}, []))

    def test_rejects_unknown_shapes_and_rates(self):
        raw = bytes([20, 0, 0, 0, 1, 0, 4, 0])
        with self.assertRaises(ValueError):
            _decode_tag(raw, {}, [0, 1])
        with self.assertRaises(ValueError):
            _decode_tag(raw, {4: "Example"}, [0])
        with self.assertRaises(ValueError):
            LfoDecoder(b"", b"")
