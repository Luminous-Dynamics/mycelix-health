#!/usr/bin/env python3
"""Validate AgeWell CCG JSON fixtures against the versioned Draft 2020-12 schema.

This checks shape and declared invariants only. It does not establish clinical truth,
instrument scoring validity, consent authority, source authenticity or regulatory compliance.
"""
from __future__ import annotations
import argparse
import json
import sys
from pathlib import Path

try:
    from jsonschema import Draft202012Validator, FormatChecker
except ImportError as exc:
    raise SystemExit(
        "Missing development dependency. Install with: "
        "python -m pip install -r scripts/agewell/requirements.txt"
    ) from exc

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_SCHEMA = REPO_ROOT / "docs/agewell/schemas/ccg-assertion-v0.1.schema.json"
DEFAULT_FIXTURES = REPO_ROOT / "docs/agewell/fixtures"
ICF_PREFIX = {
    "body_functions": "b",
    "body_structures": "s",
    "activities_participation": "d",
    "environmental_factors": "e",
}

def load_validator(schema_path: Path) -> Draft202012Validator:
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema, format_checker=FormatChecker())

def validate_document(document: dict, validator: Draft202012Validator) -> list[str]:
    errors = [
        f"{list(error.absolute_path) or ['<root>']}: {error.message}"
        for error in validator.iter_errors(document)
    ]
    # JSON Schema cannot express ICF code-prefix/component correspondence.
    mapping = document.get("icf_mapping")
    if isinstance(mapping, dict):
        prefix = ICF_PREFIX.get(mapping.get("component"))
        code = mapping.get("code", "")
        if prefix and not code.startswith(prefix):
            errors.append(
                f"icf_mapping.code: component {mapping.get('component')!r} "
                f"requires code prefix {prefix!r}"
            )
    return errors

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--schema", type=Path, default=DEFAULT_SCHEMA)
    parser.add_argument("--fixtures", type=Path, default=DEFAULT_FIXTURES)
    args = parser.parse_args()
    validator = load_validator(args.schema)
    files = sorted(args.fixtures.rglob("*.json"))
    if not files:
        print(f"No JSON fixtures found under {args.fixtures}", file=sys.stderr)
        return 2
    failed = 0
    for path in files:
        try:
            document = json.loads(path.read_text(encoding="utf-8"))
            errors = validate_document(document, validator)
        except (OSError, json.JSONDecodeError) as exc:
            errors = [str(exc)]
        if errors:
            failed += 1
            print(f"FAIL {path}")
            for error in errors:
                print(f"  - {error}")
        else:
            print(f"PASS {path}")
    print(f"\nValidated {len(files)} fixture(s): {len(files)-failed} passed, {failed} failed")
    return 1 if failed else 0

if __name__ == "__main__":
    raise SystemExit(main())
