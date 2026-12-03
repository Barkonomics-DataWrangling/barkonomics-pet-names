"""Compare every native Excel matching/analysis row with independent R exports."""
import argparse
import base64
import gzip
import json
import math
from pathlib import Path

import openpyxl
import pandas as pd

parser = argparse.ArgumentParser()
parser.add_argument("workbook", type=Path)
parser.add_argument("reference_directory", type=Path)
parser.add_argument("--sheet", default="analysis_verification_export")
args = parser.parse_args()
names = [
    "dogs_with_baby_name_measures", "zip_income", "dogs_with_income", "dogs_for_income_comparison",
    "dog_income_coverage", "income_comparison_selection", "income_group_dog_counts",
    "income_group_decade_shares", "income_group_recognition_shares", "income_group_average_years",
    "income_peak_decade_shares", "income_highest_rank_decade_shares", "income_decade_tie_summary",
    "names_behind_1920s_peak", "area_name_years", "areas_with_capped_income", "income_line_values",
]
scalar = "income_year_change_per_50000"
lists = ["top100_decades", "peak_birth_count_decades", "best_rank_decades"]
floats = ["average_baby_birth_year", "income_cv", "share_with_top100_name", "recognized_name_share",
          "mean_baby_birth_year", "lower_quartile_year", "upper_quartile_year", "share_of_recognized_dogs",
          "share_with_ties", "fitted_name_year"]
workbook = openpyxl.load_workbook(args.workbook, read_only=True, data_only=True)
sheet_rows = workbook[args.sheet].values
headers = next(sheet_rows)
assert set(headers) == {"output", "part", "row_count", "gzip_base64"}
pages = {name: {} for name in names + [scalar]}
for values in sheet_rows:
    page = dict(zip(headers, values))
    name, part = page["output"], page["part"]
    assert name in pages, f"Unexpected output: {name}"
    assert isinstance(part, int) and part >= 0 and part not in pages[name], (name, part)
    payload = json.loads(gzip.decompress(base64.b64decode(page["gzip_base64"], validate=True)))
    assert set(payload) == {"columns", "rows"}
    assert len(payload["rows"]) == page["row_count"]
    assert all(len(row) == len(payload["columns"]) for row in payload["rows"])
    pages[name][part] = payload
workbook.close()
tables = {}
for name, parts in pages.items():
    assert parts and sorted(parts) == list(range(len(parts))), f"Missing pages: {name}"
    columns = parts[0]["columns"]
    assert len(columns) == len(set(columns))
    rows = []
    for part in range(len(parts)):
        assert parts[part]["columns"] == columns
        rows.extend(parts[part]["rows"])
    tables[name] = pd.DataFrame(rows, columns=columns)

for name in names:
    actual = tables[name].copy()
    expected = pd.DataFrame(json.loads((args.reference_directory / f"r_{name}.json").read_text()))
    columns = list(expected.columns)
    assert set(actual.columns) == set(columns), f"Schema differs: {name}"
    actual = actual[columns]
    for column in lists:
        if column in columns:
            # Both an absent M list and R's empty list represent no decade matches.
            expected[column] = expected[column].map(lambda value: tuple(value) if isinstance(value, list) else ())
            actual[column] = actual[column].map(lambda value: tuple(value) if isinstance(value, list) else ())
    keys = [column for column in columns if column not in floats + lists]
    expected = expected.sort_values(keys).reset_index(drop=True)
    actual = actual.sort_values(keys).reset_index(drop=True)
    for column in columns:
        expected[column] = expected[column].where(expected[column].notna(), None)
        actual[column] = actual[column].where(actual[column].notna(), None)
        pd.testing.assert_series_equal(expected[column], actual[column], check_dtype=False,
                                       check_exact=column not in floats, rtol=0, atol=1e-8)
    print(f"PASS native Excel: {name}: {len(actual):,} rows")

# Recover the R fitted slope from two distinct x values; no Excel result enters the reference.
line = pd.DataFrame(json.loads((args.reference_directory / "r_income_line_values.json").read_text()))
line = line.sort_values("income_in_50000s")
expected_slope = (line.iloc[-1]["fitted_name_year"] - line.iloc[0]["fitted_name_year"]) / (line.iloc[-1]["income_in_50000s"] - line.iloc[0]["income_in_50000s"])
assert tables[scalar].shape == (1, 1) and list(tables[scalar].columns) == ["value"]
slope = tables[scalar].iloc[0]["value"]
assert math.isclose(slope, expected_slope, rel_tol=0, abs_tol=1e-8)
print(f"PASS native Excel slope per $50,000: {slope:.12f}")
