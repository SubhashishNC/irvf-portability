import unittest
from jsonschema import ValidationError
from demo import load, cents, findings, validator


class Portability(unittest.TestCase):
    def test_shared_results(self):
        for name in ("bank", "insurer"):
            policy, rows = load(name)
            self.assertEqual(rows[0]["interest_cents"], 10000)
            self.assertEqual(rows[0]["withheld_cents"], 24000)
            self.assertEqual(findings(rows[0], policy), ["REVIEW_AMOUNT"])
            self.assertEqual(findings(rows[1], policy), [])

    def test_policy_isolation(self):
        policy, rows = load("insurer")
        before = [findings(row, policy) for row in rows]
        after = [findings(row, dict(policy, require_group=False)) for row in rows]
        self.assertEqual(before, [["REVIEW_AMOUNT"], [], ["LOCAL_GROUP"]])
        self.assertEqual(after, [["REVIEW_AMOUNT"], [], []])

    def test_missing_is_not_zero(self):
        record = {"form": "1099-INT", "interest_cents": 100}
        with self.assertRaises(ValidationError):
            validator.validate(record)
        validator.validate(dict(record, withheld_cents=0))

    def test_no_silent_rounding(self):
        with self.assertRaises(ValueError):
            cents("100.001", "dollars")

    def test_two_findings(self):
        policy, rows = load("insurer")
        row = dict(rows[0])
        del row["group_ref"]
        self.assertEqual(findings(row, policy), ["REVIEW_AMOUNT", "LOCAL_GROUP"])

    def test_third_layout_before_and_after(self):
        policy, rows = load("third")
        self.assertEqual(len(rows), 2)
        self.assertEqual([r["interest_cents"] for r in rows], [10000, 10000])
        self.assertEqual([r["withheld_cents"] for r in rows], [24000, 2400])
        self.assertEqual([findings(r, policy) for r in rows],
                         [["REVIEW_AMOUNT"], []])
