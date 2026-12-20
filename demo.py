"""Local demonstration for invented single-interest records only."""
import csv
import json
import re
from pathlib import Path
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parent
schema = json.loads((ROOT / "record.schema.json").read_text())
Draft202012Validator.check_schema(schema)
validator = Draft202012Validator(schema)


def cents(value, unit):
    if unit == "cents" and re.fullmatch(r"[0-9]+", value):
        return int(value)
    if unit == "dollars" and re.fullmatch(r"[0-9]+[.][0-9]{2}", value):
        return int(value.replace(".", ""))
    raise ValueError("Expected unsigned cents or a dollar string with two decimals")


def load(name):
    profile = json.loads((ROOT / "mappings" / (name + ".json")).read_text())
    path = ROOT / "examples" / profile["file"]
    with path.open(encoding="utf-8", newline="") as source:
        if path.suffix == ".csv":
            rows = list(csv.DictReader(source))
        elif path.suffix == ".json":
            rows = json.load(source)
        else:
            raise ValueError("Expected CSV or JSON")
    return profile, [normalize(row, profile) for row in rows]


def normalize(row, profile):
    record = {"form": "1099-INT"}
    for field in ("interest", "withheld"):
        record[field + "_cents"] = cents(row[profile[field]], profile["unit"])
    if "group" in profile and profile["group"] in row:
        record["group_ref"] = row[profile["group"]]
    validator.validate(record)
    return record


def findings(record, profile):
    validator.validate(record)
    flags = []
    if record["withheld_cents"] > record["interest_cents"]:
        flags.append("REVIEW_AMOUNT")
    if profile["require_group"] and "group_ref" not in record:
        flags.append("LOCAL_GROUP")
    return flags


if __name__ == "__main__":
    for path in sorted((ROOT / "mappings").glob("*.json")):
        policy, records = load(path.stem)
        for number, record in enumerate(records, 1):
            print(path.stem, number, ",".join(findings(record, policy)) or "CLEAR")
