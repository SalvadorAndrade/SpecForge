from __future__ import annotations

import json
from pathlib import Path
import unittest

from jsonschema import Draft202012Validator, FormatChecker

from specforge.context.common import load_schema, validate_instance


ROOT = Path(__file__).parent / "fixtures/context"


class SchemaTests(unittest.TestCase):
    def test_checkpoint_and_handoff_schemas_validate_against_meta_schema(self):
        for name in ("context-checkpoint.schema.json", "context-handoff.schema.json", "context-handoff-v1.1.schema.json"):
            with self.subTest(schema=name):
                schema = load_schema(name)
                Draft202012Validator.check_schema(schema)
                FormatChecker().check(schema["$id"], "uri")

    def test_valid_fixtures_pass(self):
        for name, schema in (
            ("checkpoint.valid.json", "context-checkpoint.schema.json"),
            ("handoff.valid.json", "context-handoff.schema.json"),
            ("handoff.v1.1.valid.json", "context-handoff-v1.1.schema.json"),
        ):
            with self.subTest(fixture=name):
                value = json.loads((ROOT / name).read_text(encoding="utf-8"))
                self.assertEqual([], validate_instance(schema, value))

    def test_invalid_fixtures_fail(self):
        cases = (
            ("checkpoint.invalid-empty-objective.json", "context-checkpoint.schema.json"),
            ("handoff.invalid-no-authorization.json", "context-handoff.schema.json"),
            ("handoff.v1.1.invalid-integrity.json", "context-handoff-v1.1.schema.json"),
        )
        for name, schema in cases:
            with self.subTest(fixture=name):
                value = json.loads((ROOT / name).read_text(encoding="utf-8"))
                self.assertTrue(validate_instance(schema, value))

    def test_date_time_format_is_asserted_not_annotation_only(self):
        value = json.loads((ROOT / "checkpoint.valid.json").read_text(encoding="utf-8"))
        value["created_at"] = "not-a-date"
        self.assertTrue(validate_instance("context-checkpoint.schema.json", value))

    def test_schema_rejects_derived_self_containing_commit_field(self):
        value = json.loads((ROOT / "checkpoint.valid.json").read_text(encoding="utf-8"))
        value["containing_commit"] = "f" * 40
        self.assertTrue(validate_instance("context-checkpoint.schema.json", value))

    def test_schema_rejects_empty_scope_and_malformed_identifiers(self):
        value = json.loads((ROOT / "checkpoint.valid.json").read_text(encoding="utf-8"))
        value["authorized_scope"] = ["   "]
        value["checkpoint_id"] = "bad"
        self.assertGreaterEqual(len(validate_instance("context-checkpoint.schema.json", value)), 2)


if __name__ == "__main__":
    unittest.main()
