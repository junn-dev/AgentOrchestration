import csv
import io
import json

import pytest

from src.common.csv_export import escape_csv_field, records_to_csv, records_to_json


@pytest.mark.parametrize(
    "value",
    ["=SUM(A1:A2)", "+cmd", "-10", "@HYPERLINK(A1)", "\t=SUM(A1)", "\r=SUM(A1)"],
)
def test_csv_field_escapes_formula_prefixes(value):
    assert escape_csv_field(value) == f"'{value}"


@pytest.mark.parametrize("value", ["plain text", "  =not_formula", "42", "", None])
def test_csv_field_preserves_safe_values(value):
    expected = "" if value is None else str(value)

    assert escape_csv_field(value) == expected


def test_records_to_csv_escapes_only_csv_output():
    records = [
        {"name": "=IMPORTXML(A1)", "count": 5},
        {"name": "normal", "count": "+10"},
    ]

    output = records_to_csv(records, columns=["name", "count"])
    rows = list(csv.DictReader(io.StringIO(output)))

    assert rows == [
        {"name": "'=IMPORTXML(A1)", "count": "5"},
        {"name": "normal", "count": "'+10"},
    ]


def test_records_to_json_preserves_original_values():
    records = [{"name": "=IMPORTXML(A1)", "count": "+10"}]

    output = records_to_json(records)

    assert json.loads(output) == records
