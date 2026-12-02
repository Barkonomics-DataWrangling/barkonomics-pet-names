"""Compare every output row, preserving multiplicities; run after export_baby_reference.R."""
import runpy
import sys
from pathlib import Path
import pandas as pd

output_directory = Path(sys.argv[1])
python_tables = runpy.run_path("translations/python/baby_names.py")
output_tables = [
    "baby_names_yearly_prepared", "baby_names_rank_by_decade_prepared",
    "baby_names_top100_by_decade_prepared", "all_distinct_baby_names",
    "baby_names_peak_birth_count_decade", "baby_names_best_rank_decade",
    "baby_names_average_birth_year",
]
for table_name in output_tables:
    reference = pd.read_csv(output_directory / f"r_{table_name}.csv", keep_default_na=False)
    sort_columns = list(reference.columns)
    reference = reference.sort_values(sort_columns).reset_index(drop=True)
    for framework in ["python", "sql"]:
        if framework == "python":
            actual = python_tables[table_name]
        else:
            actual = pd.read_csv(output_directory / f"sql_{table_name}.csv", keep_default_na=False)
        actual = actual[sort_columns].sort_values(sort_columns).reset_index(drop=True)
        pd.testing.assert_frame_equal(
            reference, actual, check_dtype=False,
            check_exact=table_name != "baby_names_average_birth_year",
            rtol=0, atol=1e-9,
        )
        print(f"PASS {framework}: {table_name}: {len(actual):,} rows")
