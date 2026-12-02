"""Read native Excel-saved outputs without recalculating or rewriting the workbook."""
import argparse
import csv
from pathlib import Path
import openpyxl
import pandas as pd

parser = argparse.ArgumentParser()
parser.add_argument("workbook", type=Path)
parser.add_argument("dog_reference_directory", type=Path)
parser.add_argument("baby_reference_directory", type=Path)
args = parser.parse_args()
workbook = openpyxl.load_workbook(args.workbook, read_only=True, data_only=True)
rows = workbook["dogs_prepared"].values
columns = next(rows)
actual = pd.DataFrame(rows, columns=columns).fillna("")
reference = pd.read_csv(args.dog_reference_directory / "r_dogs_prepared.csv", dtype={"zipcode": str}, keep_default_na=False)
assert set(columns) == set(reference.columns), "Prepared-dog columns differ from R"
pd.testing.assert_frame_equal(
    actual.sort_values("source_row_id").reset_index(drop=True),
    reference[list(columns)].sort_values("source_row_id").reset_index(drop=True),
    check_dtype=False, check_exact=True,
)
print(f"PASS native Excel: {len(actual):,} prepared dogs; every output field matches R")
membership_rows = workbook["license_membership"].values
membership_columns = next(membership_rows)
membership = pd.DataFrame(membership_rows, columns=membership_columns)
expected_membership = pd.read_csv(args.dog_reference_directory / "r_license_membership.csv")
assert set(membership_columns) == set(expected_membership.columns), "Membership columns differ from R"
pd.testing.assert_frame_equal(
    membership.sort_values("source_row_id").reset_index(drop=True),
    expected_membership[list(membership_columns)].sort_values("source_row_id").reset_index(drop=True),
    check_dtype=False, check_exact=True,
)
print(f"PASS native Excel: {len(membership):,} source memberships; every group assignment matches R")
counts = dict(list(workbook["baby_reference_counts"].values)[1:])
for name, actual_count in counts.items():
    with (args.baby_reference_directory / f"r_{name}.csv").open(newline="") as source:
        reader = csv.reader(source)
        next(reader)
        expected_count = sum(1 for row in reader)
    assert actual_count == expected_count, (name, actual_count, expected_count)
    print(f"PASS native Excel count only: {name}: {actual_count:,}")
assert len(counts) == 7, "The workbook must contain all seven reference counts"
print("Baby row contents, income and analysis require separate verification.")
workbook.close()
