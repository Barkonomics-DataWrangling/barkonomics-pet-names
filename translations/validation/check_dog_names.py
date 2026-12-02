"""Compare output records, source correspondence and every matching decision with R."""
import runpy
import sys
from pathlib import Path
import pandas as pd

output_directory = Path(sys.argv[1])
python_tables = runpy.run_path("translations/python/dog_names.py")
output_tables = ["dogs_prepared", "license_membership", "license_groups_table", "missing_by_zip",
                 "accepted_term_changes", "same_zip_links", "cross_zip_links",
                 "cross_zip_priority_review", "accepted_license_links"]
for table_name in output_tables:
    reference = pd.read_csv(output_directory / f"r_{table_name}.csv", keep_default_na=False,
                            dtype={"zipcode": "str"})
    columns = list(reference.columns)
    actual = python_tables[table_name][columns].copy()
    # CSV serializes missing ZIPs as NA; preserve literal postcode strings otherwise.
    if "zipcode" in columns:
        actual["zipcode"] = actual["zipcode"].fillna("NA")
    if "same_zip_connection_takes_priority" in columns:
        reference["same_zip_connection_takes_priority"] = reference["same_zip_connection_takes_priority"].replace({"NA": pd.NA, "TRUE": True, "FALSE": False}).astype("boolean")
        actual["same_zip_connection_takes_priority"] = actual["same_zip_connection_takes_priority"].replace({"NA": pd.NA, "TRUE": True, "FALSE": False}).astype("boolean")
    reference = reference.sort_values(columns).reset_index(drop=True)
    actual = actual.sort_values(columns).reset_index(drop=True)
    if table_name == "missing_by_zip":
        pd.testing.assert_series_equal(reference["missing_name_share"], actual["missing_name_share"], check_dtype=False, check_exact=False, rtol=0, atol=1e-15)
        reference = reference.drop(columns="missing_name_share")
        actual = actual.drop(columns="missing_name_share")
    pd.testing.assert_frame_equal(reference, actual, check_dtype=False, check_exact=True)
    print(f"PASS python: {table_name}: {len(actual):,} rows")

for table_name in output_tables:
    reference = pd.read_csv(output_directory / f"r_{table_name}.csv", keep_default_na=False, dtype={"zipcode": "str"})
    actual = pd.read_csv(output_directory / f"sql_{table_name}.csv", keep_default_na=False, dtype={"zipcode": "str"})
    columns = list(reference.columns)
    if "same_zip_connection_takes_priority" in columns:
        reference["same_zip_connection_takes_priority"] = reference["same_zip_connection_takes_priority"].replace({"NA": pd.NA, "TRUE": True, "FALSE": False}).astype("boolean")
        actual["same_zip_connection_takes_priority"] = actual["same_zip_connection_takes_priority"].replace({"NA": pd.NA, "TRUE": True, "FALSE": False}).astype("boolean")
    reference = reference.sort_values(columns).reset_index(drop=True)
    actual = actual[columns].sort_values(columns).reset_index(drop=True)
    if table_name == "missing_by_zip":
        pd.testing.assert_series_equal(reference["missing_name_share"], actual["missing_name_share"], check_dtype=False, check_exact=False, rtol=0, atol=1e-15)
        reference = reference.drop(columns="missing_name_share")
        actual = actual.drop(columns="missing_name_share")
    pd.testing.assert_frame_equal(reference, actual, check_dtype=False, check_exact=True)
    print(f"PASS sql: {table_name}: {len(actual):,} rows")
