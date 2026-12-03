"""Run after preparation and matching. Each summary has the same denominator as R."""
import pandas as pd
import statsmodels.formula.api as smf

dogs_with_income = dogs_with_baby_name_measures.merge(zip_income, on="zipcode", how="left", validate="many_to_one")
dogs_for_coverage_report = dogs_with_income.assign(geographic_coverage="Outside NYC rule")
dogs_for_coverage_report.loc[dogs_for_coverage_report["in_nyc"].eq(True), "geographic_coverage"] = "Selected by NYC rule"
dogs_for_coverage_report.loc[dogs_for_coverage_report["in_nyc"].isna(), "geographic_coverage"] = "ZIP absent from lookup"
dog_income_coverage = dogs_for_coverage_report.groupby(["geographic_coverage", "income_status"], dropna=False, as_index=False).agg(estimated_dogs=("source_row_id", "size"))
coverage_treatments = dog_income_coverage.assign(comparison_treatment="Exclude: income unavailable")
coverage_treatments.loc[coverage_treatments["income_status"].eq("estimate"), "comparison_treatment"] = "Retain: ordinary estimate"
coverage_treatments.loc[coverage_treatments["income_status"].eq("$250,000 or more"), "comparison_treatment"] = "Retain: capped estimate"
coverage_treatments.loc[coverage_treatments["geographic_coverage"].eq("Outside NYC rule"), "comparison_treatment"] = "Exclude: outside NYC rule"
coverage_treatments.loc[coverage_treatments["geographic_coverage"].eq("ZIP absent from lookup"), "comparison_treatment"] = "Exclude: unmatched ZIP"
income_comparison_selection = coverage_treatments.groupby("comparison_treatment", as_index=False).agg(estimated_dogs=("estimated_dogs", "sum"))
dogs_in_nyc = dogs_with_income.loc[dogs_with_income["in_nyc"].eq(True)]
dogs_for_income_comparison = dogs_in_nyc.loc[dogs_in_nyc["income_status"].isin(["estimate", "$250,000 or more"])]
income_group_dog_counts = dogs_for_income_comparison.groupby("income_group", as_index=False).agg(dogs_in_income_group=("source_row_id", "size"))

# Drop missing exploded rows: they supply no decade match but remain in the denominator.
dog_decade_matches = dogs_for_income_comparison[["source_row_id", "income_group", "top100_decades"]].explode("top100_decades").dropna(subset=["top100_decades"]).rename(columns={"top100_decades": "decade"})
income_group_decade_counts = dog_decade_matches.groupby(["income_group", "decade"], as_index=False).agg(dogs_with_top100_name=("source_row_id", "size"))
income_group_decade_totals = income_group_decade_counts.merge(income_group_dog_counts, on="income_group", validate="many_to_one")
income_group_decade_shares = income_group_decade_totals.assign(share_with_top100_name=income_group_decade_totals["dogs_with_top100_name"] / income_group_decade_totals["dogs_in_income_group"])
income_group_recognition_counts = dogs_for_income_comparison.groupby("income_group", as_index=False).agg(dogs_in_income_group=("source_row_id", "size"), dogs_with_ssa_name=("name_appears_in_ssa", "sum"))
income_group_recognition_shares = income_group_recognition_counts.assign(recognized_name_share=income_group_recognition_counts["dogs_with_ssa_name"] / income_group_recognition_counts["dogs_in_income_group"])

dogs_with_average_name_year = dogs_for_income_comparison[["source_row_id", "name", "income_group", "average_baby_birth_year"]].dropna(subset=["average_baby_birth_year"])
income_average_year_counts = dogs_with_average_name_year.groupby("income_group", as_index=False).agg(dogs_with_average_year=("source_row_id", "size"), mean_baby_birth_year=("average_baby_birth_year", "mean"))
# pandas' linear quantile interpolation corresponds to R's default type 7.
income_quartiles = dogs_with_average_name_year.groupby("income_group")["average_baby_birth_year"].quantile([0.25, 0.75]).unstack().reset_index().rename(columns={0.25: "lower_quartile_year", 0.75: "upper_quartile_year"})
income_group_average_years = income_average_year_counts.merge(income_quartiles, on="income_group", validate="one_to_one")

recognized_dogs_for_decades = dogs_for_income_comparison.loc[dogs_for_income_comparison["name_appears_in_ssa"], ["source_row_id", "income_group", "peak_birth_count_decades", "best_rank_decades"]]
recognized_dog_counts = recognized_dogs_for_decades.groupby("income_group", as_index=False).agg(recognized_dogs=("source_row_id", "size"))
decade_reference = pd.DataFrame({"decade": range(1880, 2020, 10)})
income_decade_grid = recognized_dog_counts.merge(decade_reference, how="cross")
dog_peak_decade_matches = recognized_dogs_for_decades[["source_row_id", "income_group", "peak_birth_count_decades"]].explode("peak_birth_count_decades").dropna(subset=["peak_birth_count_decades"]).rename(columns={"peak_birth_count_decades": "decade"})
peak_counts = dog_peak_decade_matches.groupby(["income_group", "decade"], as_index=False).agg(matching_dogs=("source_row_id", "size"))
peak_grid = income_decade_grid.merge(peak_counts, on=["income_group", "decade"], how="left", validate="one_to_one").fillna({"matching_dogs": 0})
income_peak_decade_shares = peak_grid.assign(share_of_recognized_dogs=peak_grid["matching_dogs"] / peak_grid["recognized_dogs"])
dog_highest_rank_decade_matches = recognized_dogs_for_decades[["source_row_id", "income_group", "best_rank_decades"]].explode("best_rank_decades").dropna(subset=["best_rank_decades"]).rename(columns={"best_rank_decades": "decade"})
rank_counts = dog_highest_rank_decade_matches.groupby(["income_group", "decade"], as_index=False).agg(matching_dogs=("source_row_id", "size"))
rank_grid = income_decade_grid.merge(rank_counts, on=["income_group", "decade"], how="left", validate="one_to_one").fillna({"matching_dogs": 0})
income_highest_rank_decade_shares = rank_grid.assign(share_of_recognized_dogs=rank_grid["matching_dogs"] / rank_grid["recognized_dogs"])

peak_matches_per_dog = dog_peak_decade_matches.groupby(["income_group", "source_row_id"], as_index=False).agg(matching_decades=("decade", "size"))
peak_matches_per_dog = peak_matches_per_dog.assign(has_ties=peak_matches_per_dog["matching_decades"] > 1)
peak_decade_ties = peak_matches_per_dog.groupby("income_group", as_index=False).agg(recognized_dogs=("source_row_id", "size"), dogs_with_ties=("has_ties", "sum")).assign(measure="Peak birth-count decade")
rank_matches_per_dog = dog_highest_rank_decade_matches.groupby(["income_group", "source_row_id"], as_index=False).agg(matching_decades=("decade", "size"))
rank_matches_per_dog = rank_matches_per_dog.assign(has_ties=rank_matches_per_dog["matching_decades"] > 1)
highest_rank_decade_ties = rank_matches_per_dog.groupby("income_group", as_index=False).agg(recognized_dogs=("source_row_id", "size"), dogs_with_ties=("has_ties", "sum")).assign(measure="Highest-ranked decade")
income_decade_tie_counts = pd.concat([peak_decade_ties, highest_rank_decade_ties], ignore_index=True)
income_decade_tie_summary = income_decade_tie_counts.assign(share_with_ties=income_decade_tie_counts["dogs_with_ties"] / income_decade_tie_counts["recognized_dogs"])
peak_example_dogs = dog_peak_decade_matches.query("decade == 1920").merge(dogs_for_income_comparison[["source_row_id", "name"]], on="source_row_id", validate="many_to_one")
names_behind_1920s_peak = peak_example_dogs.groupby("name", as_index=False).agg(dogs=("source_row_id", "size")).sort_values("dogs", ascending=False)

recognized_dogs = dogs_for_income_comparison.loc[dogs_for_income_comparison["name_appears_in_ssa"]]
area_name_years = recognized_dogs.groupby(["zcta", "income", "income_status", "income_group"], dropna=False, as_index=False).agg(recognized_dogs=("source_row_id", "size"), mean_baby_birth_year=("average_baby_birth_year", "mean"))
areas_with_numeric_income = area_name_years.query("income_status == 'estimate'")
areas_with_capped_income = area_name_years.query("income_status == '$250,000 or more'")
areas_for_regression = areas_with_numeric_income.assign(income_in_50000s=areas_with_numeric_income["income"] / 50000)
# The formula names the outcome and predictor, as R's lm does.
# Area dog counts are weights: two dogs contribute twice, regardless of area size.
income_name_year_model = smf.wls(
    "mean_baby_birth_year ~ income_in_50000s",
    data=areas_for_regression, weights=areas_for_regression["recognized_dogs"],
).fit()
income_line_coefficients = income_name_year_model.params
income_year_change_per_50000 = income_line_coefficients["income_in_50000s"]
fitted_area_name_years = income_name_year_model.predict(areas_for_regression)
income_line_values = areas_for_regression.assign(fitted_name_year=fitted_area_name_years).sort_values("income")
