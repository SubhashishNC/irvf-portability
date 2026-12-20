# IRVF | Three file layouts, one interest check
[![IRVF portability tests](https://github.com/SubhashishNC/irvf-portability/actions/workflows/irvf-tests.yml/badge.svg)](https://github.com/SubhashishNC/irvf-portability/actions/workflows/irvf-tests.yml)

The Information Return Validation Framework (IRVF) example shows how three fictional filers can use the same check on a small subset of Form 1099-INT fields. The demonstration evaluates each record locally. It never looks up transactions or contacts a payment system.

| Example | Format | Interest field | Withholding field | Units |
| --- | --- | --- | --- | --- |
| Bank | CSV | interestMinor | taxMinor | cents |
| Group insurer | JSON array | interestUSD | retainedUSD | dollars |
| Third filer | CSV | yieldUSD | heldUSD | dollars |

A mapping identifies each field and its units. The program converts the amounts to whole cents. JSON Schema Draft 2020-12 checks the common record structure. Python flags withholding above interest for human review in this simplified example. Only the insurer asks for a group reference.

## Run the demonstration

Use Python 3.11 or 3.12. From the folder containing demo.py, run the following in a fresh virtual environment.

```sh
python -m pip install -r requirements.txt
python demo.py
python -m unittest -v
```

If you already have a PowerShell variable called $python pointing to the environment's interpreter, use these commands instead.

```powershell
& $python -m pip install -r requirements.txt
& $python demo.py
& $python -m unittest -v
```

## Expected output

```text
bank 1 REVIEW_AMOUNT
bank 2 CLEAR
insurer 1 REVIEW_AMOUNT
insurer 2 CLEAR
insurer 3 LOCAL_GROUP
third 1 REVIEW_AMOUNT
third 2 CLEAR
```

The third file keeps two snapshots of the same fictional scenario in separate rows. With $100 of interest, $240 withheld triggers review. Changing withholding to $24 clears that check. The insurer's third record lacks a group reference. CLEAR means only that the enabled checks found no issue.

Six automated tests cover the shared rule, policy isolation, missing versus zero, excess decimal precision, simultaneous findings and both third-layout outcomes. Expect six tests and OK.

## Try a fourth layout without editing demo.py

1. Create examples/fourth.csv with the following two lines. Use a plain text editor and UTF-8 without a byte order mark.

```csv
earnings,deducted
100.00,240.00
```

2. Save this configuration as mappings/fourth.json.

```json
{
  "file": "fourth.csv",
  "unit": "dollars",
  "interest": "earnings",
  "withheld": "deducted",
  "require_group": false
}
```

3. Rerun the demo. Find fourth 1 REVIEW_AMOUNT. Change 240.00 to 24.00 and rerun. Expect fourth 1 CLEAR. The other seven lines should be unchanged. A new layout needs its own automated test if you want it covered by the suite.

## Scope and limitations

Use only trusted, fictional files and mappings. Use unique headers and keys. Duplicate names can silently discard values. Keep one unit per file, unsigned integer strings for cents or dollar strings with two decimal places. A missing mapped amount or invalid format can stop the run. An omitted optional group field differs from a blank string, which fails schema validation.

This proposed schema and illustrative controls do not implement a complete tax rule library, validate real returns or establish regulatory compliance. More formats, forms and mixed units require additional implementation and testing.

## Feedback

Can you reproduce both results with different field names? Which part of the mapping instructions was unclear? Open an issue with the version, fictional example, expected and actual results, and any code changes needed. Never post real tax records, internal layouts, confidential code or personal information.
