"""Full preparation-to-analysis parity, including ordered decade lists and missing values."""
import json
import runpy
import sys
from pathlib import Path
import pandas as pd

output_directory = Path(sys.argv[1])
python_tables = {}
for module in ["dog_names", "baby_names", "dog_baby_matching", "income_areas", "final_analysis"]:
    python_tables.update(runpy.run_path(f"translations/python/{module}.py", init_globals=python_tables))
output_tables = [
    "dogs_with_baby_name_measures", "zip_income", "dogs_with_income", "dogs_for_income_comparison",
    "dog_income_coverage", "income_comparison_selection", "income_group_dog_counts",
    "income_group_decade_shares", "income_group_recognition_shares", "income_group_average_years",
    "income_peak_decade_shares", "income_highest_rank_decade_shares", "income_decade_tie_summary",
    "names_behind_1920s_peak", "area_name_years", "areas_with_capped_income", "income_line_values",
]
list_columns = ["top100_decades", "peak_birth_count_decades", "best_rank_decades"]
float_columns = ["average_baby_birth_year", "income_cv", "share_with_top100_name", "recognized_name_share",
                 "mean_baby_birth_year", "lower_quartile_year", "upper_quartile_year", "share_of_recognized_dogs",
                 "share_with_ties", "fitted_name_year"]
for table_name in output_tables:
    reference = pd.DataFrame(json.loads((output_directory / f"r_{table_name}.json").read_text()))
    for framework in ["python", "sql"]:
        if framework == "python":
            actual = python_tables[table_name].copy()
        else:
            actual = pd.DataFrame(json.loads((output_directory / f"sql_{table_name}.json").read_text()))
        columns = list(reference.columns)
        actual = actual[columns]
        expected = reference.copy()
        for column in list_columns:
            if column in columns:
                expected[column] = expected[column].map(lambda value: tuple(value) if isinstance(value, list) else ())
                actual[column] = actual[column].map(lambda value: tuple(value) if isinstance(value, list) else ())
        sort_columns = [column for column in columns if column not in float_columns + list_columns]
        expected = expected.sort_values(sort_columns).reset_index(drop=True)
        actual = actual.sort_values(sort_columns).reset_index(drop=True)
        for column in columns:
            # Normalize missing representations without converting identifiers to numbers.
            expected[column] = expected[column].where(expected[column].notna(), None)
            actual[column] = actual[column].where(actual[column].notna(), None)
            pd.testing.assert_series_equal(
                expected[column], actual[column], check_dtype=False,
                check_exact=column not in float_columns, rtol=0, atol=1e-8,
            )
        print(f"PASS {framework}: {table_name}: {len(actual):,} rows")
print("Python slope per $50,000:", python_tables["income_year_change_per_50000"])
