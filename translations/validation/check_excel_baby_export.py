"""Decode every native Excel-exported baby-reference row and compare with R."""
import argparse
import base64
import gzip
import json
from pathlib import Path

import openpyxl
import pandas as pd

parser = argparse.ArgumentParser()
parser.add_argument("workbook", type=Path)
parser.add_argument("reference_directory", type=Path)
parser.add_argument("--sheet", default="baby_verification_export")
args = parser.parse_args()
names = {
    "baby_names_yearly_prepared", "baby_names_rank_by_decade_prepared",
    "baby_names_top100_by_decade_prepared", "all_distinct_baby_names",
    "baby_names_peak_birth_count_decade", "baby_names_best_rank_decade",
    "baby_names_average_birth_year",
}
workbook = openpyxl.load_workbook(args.workbook, read_only=True, data_only=True)
sheet_rows = workbook[args.sheet].values
headers = next(sheet_rows)
assert set(headers) == {"output", "part", "row_count", "gzip_base64"}
pages = {name: {} for name in names}
for values in sheet_rows:
    page = dict(zip(headers, values))
    name, part = page["output"], page["part"]
    assert name in names, f"Unexpected output: {name}"
    assert isinstance(part, int) and part >= 0 and part not in pages[name], (name, part)
    payload = json.loads(gzip.decompress(base64.b64decode(page["gzip_base64"], validate=True)))
    assert set(payload) == {"columns", "rows"}
    assert len(payload["rows"]) == page["row_count"]
    assert all(len(row) == len(payload["columns"]) for row in payload["rows"])
    pages[name][part] = payload
workbook.close()

for name in sorted(names):
    output_pages = pages[name]
    assert output_pages, f"Missing output: {name}"
    assert sorted(output_pages) == list(range(len(output_pages))), f"Missing page: {name}"
    columns = output_pages[0]["columns"]
    assert len(columns) == len(set(columns)), f"Duplicate columns: {name}"
    rows = []
    for part in range(len(output_pages)):
        payload = output_pages[part]
        assert payload["columns"] == columns, f"Inconsistent columns: {name}"
        rows.extend(payload["rows"])
    actual = pd.DataFrame(rows, columns=columns)
    expected = pd.read_csv(args.reference_directory / f"r_{name}.csv", keep_default_na=False)
    assert set(columns) == set(expected.columns), f"Schema differs: {name}"
    keys = ["name"] if name.endswith("average_birth_year") else columns
    actual = actual.sort_values(keys).reset_index(drop=True)
    expected = expected[columns].sort_values(keys).reset_index(drop=True)
    if name.endswith("average_birth_year"):
        pd.testing.assert_series_equal(actual["name"], expected["name"], check_dtype=False)
        pd.testing.assert_series_equal(actual["average_birth_year"], expected["average_birth_year"], check_dtype=False, check_exact=False, atol=1e-9, rtol=0)
    else:
        pd.testing.assert_frame_equal(actual, expected, check_dtype=False, check_exact=True)
    print(f"PASS native Excel full rows: {name}: {len(actual):,}")
