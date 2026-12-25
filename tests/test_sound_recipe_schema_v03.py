import copy
import json
import unittest
from pathlib import Path
from jsonschema import Draft202012Validator
from tests.test_sound_recipe_schema_v02 import valid_recipe

ROOT = Path(__file__).resolve().parents[1]

class SoundRecipeSchemaV03Tests(unittest.TestCase):
    def test_scopes_and_closed_objects(self):
        schema = json.loads((ROOT / 'schemas/sound-recipe-schema-v0.3.json').read_text(encoding='utf-8'))
        Draft202012Validator.check_schema(schema)
        validator = Draft202012Validator(schema)
        recipe = valid_recipe()
        recipe['schema_version'] = '0.3'
        recipe['parameters'][0]['scope'] = 'layer'
        common = {'id': 'fxb_sax_chamber_reverb_time', 'value': 2, 'evidence_status': 'hypothesis', 'scope': 'program_common'}
        recipe['parameters'].append(common)
        self.assertTrue(validator.is_valid(recipe))
        wrong = copy.deepcopy(recipe); wrong['parameters'][1]['layer_index'] = 0
        self.assertFalse(validator.is_valid(wrong))
        wrong = copy.deepcopy(recipe); del wrong['parameters'][0]['layer_index']
        self.assertFalse(validator.is_valid(wrong))
        wrong = copy.deepcopy(recipe); wrong['parameters'][1]['scope'] = 'unknown'
        self.assertFalse(validator.is_valid(wrong))
        wrong = copy.deepcopy(recipe); wrong['parameters'][1]['extra'] = 1
        self.assertFalse(validator.is_valid(wrong))

    def test_report_schema_new_mapping_is_closed_and_blocked(self):
        schema = json.loads((ROOT / 'schemas/sound-recipe-preflight-report-v0.2.json').read_text(encoding='utf-8'))
        Draft202012Validator.check_schema(schema)
        props = schema['properties']['parameters']['items']['properties']
        self.assertIn('program_common_observed_read_only', props['catalog_mapping']['enum'])
        self.assertIn('PROGRAM_CONTEXT_UNVERIFIED', props['blocking_reasons']['items']['enum'])
        self.assertEqual(False, schema['properties']['can_apply']['const'])
        self.assertFalse(schema['additionalProperties'])
        validator = Draft202012Validator(schema)
        row = {'id': 'fxb_sax_chamber_reverb_time', 'layer_index_claim': None,
               'catalog_mapping': 'program_common_observed_read_only', 'evidence_status_claim': 'hypothesis',
               'raw_reference_status': 'PROGRAM_COMMON_RESEARCH_ONLY', 'raw_reference_layers': [],
               'proof_needed': 'Context unverified', 'decision': 'blocked_read_only',
               'observation_context': 'Synthetic FX context', 'observation_provenance': 'Synthetic evidence',
               'blocking_reasons': ['PROGRAM_CONTEXT_UNVERIFIED']}
        report = {'schema_version': '0.2', 'report_kind': 'sound_recipe_preflight',
                  'status': 'research_only_blocked', 'input_schema_version': '0.3',
                  'decision': 'blocked_read_only', 'can_apply': False, 'diff_status': 'not_performed',
                  'raw_bytes_included': False, 'notice': 'Synthetic', 'errors': [],
                  'frame_binding': {'status': 'NO_LOCAL_SNAPSHOT', 'source_layer_count_claim': 1,
                                    'local_snapshot_layer_count': None, 'scope': 'unverified_or_not_bound'},
                  'parameters': [row]}
        self.assertTrue(validator.is_valid(report))
        wrong = copy.deepcopy(report); wrong['parameters'][0]['layer_index_claim'] = 0
        self.assertFalse(validator.is_valid(wrong))
        wrong = copy.deepcopy(report); wrong['parameters'][0]['raw_reference_layers'] = [1]
        self.assertFalse(validator.is_valid(wrong))
        wrong = copy.deepcopy(report); wrong['parameters'][0]['observation_provenance'] = None
        self.assertFalse(validator.is_valid(wrong))
