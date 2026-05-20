"""CSV export helpers that prevent spreadsheet formula injection."""

import csv
import io
import json
from collections.abc import Iterable, Mapping, Sequence
from typing import Any


FORMULA_PREFIXES = ("=", "+", "-", "@", "\t", "\r")


def escape_csv_field(value: Any) -> str:
    """Return a spreadsheet-safe CSV field value."""
    if value is None:
        return ""

    text = str(value)
    if text.startswith(FORMULA_PREFIXES):
        return f"'{text}"
    return text


def records_to_csv(
    records: Iterable[Mapping[str, Any]],
    columns: Sequence[str],
) -> str:
    """Serialize records as CSV with formula-like fields escaped."""
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=list(columns), extrasaction="ignore")
    writer.writeheader()

    for record in records:
        writer.writerow(
            {column: escape_csv_field(record.get(column)) for column in columns},
        )

    return output.getvalue()


def records_to_json(records: Iterable[Mapping[str, Any]]) -> str:
    """Serialize records as JSON without CSV-specific field mutation."""
    return json.dumps(list(records), ensure_ascii=False)
