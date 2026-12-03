"""Run after dog_names.py and baby_names.py in the same namespace."""
import pandas as pd

baby_name_recognition_reference = all_distinct_baby_names.assign(name_appears_in_ssa=True)
dogs_with_name_lookup = dogs_prepared.merge(baby_name_recognition_reference, on="name", how="left", validate="many_to_one")
dogs_with_name_recognition = dogs_with_name_lookup.assign(name_appears_in_ssa=dogs_with_name_lookup["name_appears_in_ssa"].eq(True))

baby_names_top100_decade_lists = (
    baby_names_top100_by_decade_prepared.sort_values(["name", "decade"])
    .groupby("name", as_index=False).agg(top100_decades=("decade", list))
)
dogs_with_top100_decades = dogs_with_name_recognition.merge(baby_names_top100_decade_lists, on="name", how="left", validate="many_to_one")
baby_names_peak_decade_lists = (
    baby_names_peak_birth_count_decade.sort_values(["name", "peak_birth_count_decade"])
    .groupby("name", as_index=False).agg(peak_birth_count_decades=("peak_birth_count_decade", list))
)
dogs_with_peak_decades = dogs_with_top100_decades.merge(baby_names_peak_decade_lists, on="name", how="left", validate="many_to_one")
baby_names_best_rank_decade_lists = (
    baby_names_best_rank_decade.sort_values(["name", "decade"])
    .groupby("name", as_index=False).agg(best_rank_decades=("decade", list))
)
dogs_with_ranked_decades = dogs_with_peak_decades.merge(baby_names_best_rank_decade_lists, on="name", how="left", validate="many_to_one")
baby_name_average_year_reference = baby_names_average_birth_year.rename(columns={"average_birth_year": "average_baby_birth_year"})
dogs_with_baby_name_measures = dogs_with_ranked_decades.merge(baby_name_average_year_reference, on="name", how="left", validate="many_to_one")
# Missing lookup lists stay missing. When expanding, drop missing entries explicitly:
# pandas explode keeps a missing row whereas tidyr unnest drops an empty list.
