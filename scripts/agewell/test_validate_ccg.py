from __future__ import annotations
import copy
import json
import unittest
from pathlib import Path
import sys

# Make the sibling validator importable when unittest is invoked from the
# repository root (python -m unittest discover -s scripts/agewell -v).
sys.path.insert(0, str(Path(__file__).resolve().parent))

from jsonschema import Draft202012Validator, FormatChecker
from validate_ccg import validate_document

ROOT = Path(__file__).resolve().parents[2]
SCHEMA_PATH = ROOT / "docs/agewell/schemas/ccg-assertion-v0.1.schema.json"
FIXTURE_PATH = ROOT / "docs/agewell/fixtures/synthetic-environment-gap.json"
ENV_FIXTURE_PATH = ROOT / "docs/agewell/fixtures/synthetic-environment-barrier.json"

class CCGSchemaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(cls.schema)
        cls.validator = Draft202012Validator(cls.schema, format_checker=FormatChecker())
        cls.fixture = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))
        cls.env_fixture = json.loads(ENV_FIXTURE_PATH.read_text(encoding="utf-8"))

    def errors(self, document):
        return validate_document(document, self.validator)

    def test_schema_is_valid_draft_2020_12(self):
        Draft202012Validator.check_schema(self.schema)

    def test_capacity_performance_gap_fixture_is_valid(self):
        self.assertEqual(self.errors(self.fixture), [])

    def test_environment_barrier_fixture_is_valid(self):
        self.assertEqual(self.errors(self.env_fixture), [])

    def test_capacity_and_performance_are_separate_values(self):
        mapping = self.fixture["icf_mapping"]
        self.assertNotEqual(mapping["capacity_qualifier"], mapping["performance_qualifier"])
        self.assertEqual(mapping["capacity_qualifier"], 0)
        self.assertEqual(mapping["performance_qualifier"], 2)

    def test_valid_result_cannot_have_null_value(self):
        item = copy.deepcopy(self.fixture)
        item["value"] = None
        self.assertTrue(self.errors(item))

    def test_missing_result_requires_null_value_and_reason(self):
        item = copy.deepcopy(self.fixture)
        item["result_status"] = "missing"
        item["value"] = None
        self.assertTrue(self.errors(item))
        item["missingness_reason"] = "resident declined measurement"
        self.assertEqual(self.errors(item), [])

    def test_stale_result_requires_quality_flag(self):
        item = copy.deepcopy(self.fixture)
        item["result_status"] = "stale"
        self.assertTrue(self.errors(item))
        item["quality_flags"] = ["expired_validity_window"]
        self.assertEqual(self.errors(item), [])

    def test_self_report_must_have_resident_source(self):
        item = copy.deepcopy(self.fixture)
        item["epistemic_status"] = "self_reported"
        item["source_type"] = "model"
        self.assertTrue(self.errors(item))

    def test_retracted_epistemic_status_requires_retracted_result(self):
        item = copy.deepcopy(self.fixture)
        item["epistemic_status"] = "retracted"
        item["quality_flags"] = ["retracted_by_source"]
        self.assertTrue(self.errors(item))

    def test_retracted_result_requires_retracted_epistemic_status(self):
        item = copy.deepcopy(self.fixture)
        item["result_status"] = "retracted"
        item["quality_flags"] = ["retracted_by_source"]
        self.assertTrue(self.errors(item))

    def test_icf_component_must_match_code_prefix(self):
        item = copy.deepcopy(self.fixture)
        item["icf_mapping"]["code"] = "e150"
        self.assertTrue(self.errors(item))

    def test_environmental_factor_requires_effect(self):
        item = copy.deepcopy(self.fixture)
        item["icf_mapping"] = {
            "system": "http://id.who.int/icf",
            "release": "2026-01",
            "code": "e1602",
            "component": "environmental_factors"
        }
        self.assertTrue(self.errors(item))

    def test_environment_effect_cannot_be_null(self):
        item = copy.deepcopy(self.env_fixture)
        item["icf_mapping"]["environmental_effect"] = None
        self.assertTrue(self.errors(item))

    def test_not_applicable_environment_qualifier_is_nine(self):
        item = copy.deepcopy(self.env_fixture)
        item["icf_mapping"]["environmental_effect"] = {"direction":"not_applicable","qualifier":2}
        self.assertTrue(self.errors(item))

    def test_barrier_or_facilitator_cannot_use_not_applicable_qualifier(self):
        item = copy.deepcopy(self.env_fixture)
        item["icf_mapping"]["environmental_effect"]["qualifier"] = 9
        self.assertTrue(self.errors(item))

    def test_icf_release_must_be_pinned(self):
        item = copy.deepcopy(self.fixture)
        item["icf_mapping"]["release"] = "2025-01"
        self.assertTrue(self.errors(item))

    def test_environment_barrier_qualifier_must_be_0_to_4(self):
        item = copy.deepcopy(self.env_fixture)
        item["icf_mapping"]["environmental_effect"]["qualifier"] = 8
        self.assertTrue(self.errors(item))

    def test_environment_not_specified_uses_qualifier_eight(self):
        item = copy.deepcopy(self.env_fixture)
        item["icf_mapping"]["environmental_effect"] = {
            "direction": "not_specified",
            "qualifier": 8
        }
        self.assertEqual(self.errors(item), [])

    def test_material_assertion_requires_provenance(self):
        item = copy.deepcopy(self.fixture)
        del item["provenance"]
        self.assertTrue(self.errors(item))

if __name__ == "__main__":
    unittest.main()
