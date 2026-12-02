"""License preparation: explicit matching stages, followed by group propagation."""
import pandas as pd

# Match readr's empty/NA handling; other pandas default missing tokens remain literal text.
dogs_raw = pd.read_csv("data/raw/nyc-dogs-2024.csv", dtype="str", keep_default_na=False)
for column_name in dogs_raw.columns:
    dogs_raw[column_name] = dogs_raw[column_name].str.strip()
dogs_raw = dogs_raw.replace({"": pd.NA, "NA": pd.NA})
licenses_numbered = dogs_raw.assign(source_row_id=range(1, len(dogs_raw) + 1))
licenses_renamed = licenses_numbered.rename(columns={
    "animalname": "name", "animalgender": "sex", "animalbirth": "birth_year", "breedname": "breed",
    "licenseissueddate": "license_issue_date", "licenseexpireddate": "license_expiry_date",
})
licenses_renamed["birth_year"] = pd.to_numeric(licenses_renamed["birth_year"])
licenses_renamed["license_issue_date"] = pd.to_datetime(licenses_renamed["license_issue_date"])
licenses_renamed["license_expiry_date"] = pd.to_datetime(licenses_renamed["license_expiry_date"])
missing_name_labels = ["UNKNOWN", "NAME NOT PROVIDED", "NONE", "NA", ".", "NONAME"]
licenses_missingness = licenses_renamed.assign(
    missing_name=licenses_renamed["name"].isna() | licenses_renamed["name"].isin(missing_name_labels)
)
missing_by_zip = licenses_missingness.groupby("zipcode", dropna=False, as_index=False).agg(
    source_license_records=("source_row_id", "size"), missing_name_records=("missing_name", "sum")
)
missing_by_zip = missing_by_zip.assign(missing_name_share=missing_by_zip["missing_name_records"] / missing_by_zip["source_license_records"])
named_licenses = licenses_missingness.query("not missing_name").drop(columns="missing_name")
licenses_with_age = named_licenses.assign(issue_year=named_licenses["license_issue_date"].dt.year)
licenses_with_age = licenses_with_age.assign(age_at_issue=licenses_with_age["issue_year"] - licenses_with_age["birth_year"])
excluded_birth_year_licenses = licenses_with_age.query("age_at_issue < 0 or age_at_issue > 25")
usable_licenses = licenses_with_age.query("0 <= age_at_issue <= 25").drop(columns=["issue_year", "age_at_issue"])
licenses_for_formatting = usable_licenses.assign(compound_name=usable_licenses["name"].str.contains(r"\S\s+\S|[^\s-]-[^\s-]"))
licenses_uppercase = licenses_for_formatting.assign(name=licenses_for_formatting["name"].str.upper())
licenses_with_matching_names = licenses_uppercase.assign(name=licenses_uppercase["name"].str.replace(r"[\s-]", "", regex=True))

identity_columns = ["name", "sex", "birth_year", "breed"]
license_columns = identity_columns + ["zipcode", "license_issue_date", "license_expiry_date"]
licenses_unique = licenses_with_matching_names.drop_duplicates(license_columns)
license_records_a = licenses_unique[identity_columns + ["source_row_id", "zipcode", "license_issue_date", "license_expiry_date"]]
license_records_b = license_records_a
license_pairs = license_records_a.merge(license_records_b, on=identity_columns, suffixes=("_a", "_b"))
license_pairs_in_date_order = license_pairs.query("license_issue_date_b > license_issue_date_a")
license_time_differences = license_pairs_in_date_order.assign(
    time_from_expiry=license_pairs_in_date_order["license_issue_date_b"] - license_pairs_in_date_order["license_expiry_date_a"],
    time_between_issues=license_pairs_in_date_order["license_issue_date_b"] - license_pairs_in_date_order["license_issue_date_a"],
)
license_date_gaps = license_time_differences.assign(
    days_from_expiry=license_time_differences["time_from_expiry"] / pd.Timedelta(days=1),
    days_between_issues=license_time_differences["time_between_issues"] / pd.Timedelta(days=1),
).drop(columns=["time_from_expiry", "time_between_issues"])

# Revisions are resolved before renewal matching.
term_change_window_days = 14
term_change_dates = license_date_gaps.assign(
    expiry_month_a=license_date_gaps["license_expiry_date_a"].dt.month,
    expiry_month_b=license_date_gaps["license_expiry_date_b"].dt.month,
    expiry_day_a=license_date_gaps["license_expiry_date_a"].dt.day,
    expiry_day_b=license_date_gaps["license_expiry_date_b"].dt.day,
    expiry_year_a=license_date_gaps["license_expiry_date_a"].dt.year,
    expiry_year_b=license_date_gaps["license_expiry_date_b"].dt.year,
)
possible_term_changes = term_change_dates.query(
    "zipcode_a == zipcode_b and days_between_issues <= @term_change_window_days "
    "and expiry_month_a == expiry_month_b and expiry_day_a == expiry_day_b and expiry_year_b > expiry_year_a"
)
term_successors = possible_term_changes.groupby("source_row_id_a", as_index=False).agg(possible_replacements=("source_row_id_b", "size"))
term_predecessors = possible_term_changes.groupby("source_row_id_b", as_index=False).agg(possible_originals=("source_row_id_a", "size"))
accepted_term_changes = (
    possible_term_changes.merge(term_successors, on="source_row_id_a")
    .merge(term_predecessors, on="source_row_id_b")
    .query("possible_replacements == 1 and possible_originals == 1")
)
replaced_license_rows = accepted_term_changes["source_row_id_a"]
license_pairs_after_term_changes = license_date_gaps.loc[
    ~license_date_gaps["source_row_id_a"].isin(replaced_license_rows)
    & ~license_date_gaps["source_row_id_b"].isin(replaced_license_rows)
]

correction_window_days = 5
renewal_window_days = 30
moving_window_days = 7
possible_expiry_corrections = license_pairs_after_term_changes.query(
    "zipcode_a == zipcode_b and days_between_issues <= @correction_window_days and license_expiry_date_b != license_expiry_date_a"
).assign(link_reason="possible expiry correction")
possible_same_zip_renewals = license_pairs_after_term_changes.query(
    "zipcode_a == zipcode_b and license_expiry_date_b > license_expiry_date_a and -@renewal_window_days <= days_from_expiry <= @renewal_window_days"
).assign(link_reason="renewal in same ZIP")
same_zip_candidates = pd.concat([possible_same_zip_renewals, possible_expiry_corrections], ignore_index=True).drop_duplicates(["source_row_id_a", "source_row_id_b"])
same_zip_successors = same_zip_candidates.groupby("source_row_id_a", as_index=False).agg(possible_successors=("source_row_id_b", "size"))
same_zip_predecessors = same_zip_candidates.groupby("source_row_id_b", as_index=False).agg(possible_predecessors=("source_row_id_a", "size"))
same_zip_reviewed = same_zip_candidates.merge(same_zip_successors, on="source_row_id_a").merge(same_zip_predecessors, on="source_row_id_b")
same_zip_links = same_zip_reviewed.assign(link_accepted=(same_zip_reviewed["possible_successors"] == 1) & (same_zip_reviewed["possible_predecessors"] == 1))
accepted_same_zip_links = same_zip_links.query("link_accepted")

possible_cross_zip_renewals = license_pairs_after_term_changes.query(
    "zipcode_a != zipcode_b and license_expiry_date_b > license_expiry_date_a and -@moving_window_days <= days_from_expiry <= @moving_window_days"
).assign(link_reason="renewal across ZIPs")
# Missing ZIPs do not satisfy R's equality or inequality filters.
possible_cross_zip_renewals = possible_cross_zip_renewals.dropna(subset=["zipcode_a", "zipcode_b"])
cross_zip_priority_review = possible_cross_zip_renewals.assign(same_zip_connection_takes_priority=(
    possible_cross_zip_renewals["source_row_id_a"].isin(accepted_same_zip_links["source_row_id_a"])
    | possible_cross_zip_renewals["source_row_id_b"].isin(accepted_same_zip_links["source_row_id_b"])
))
remaining_cross_zip_candidates = cross_zip_priority_review.query("not same_zip_connection_takes_priority")
cross_zip_successors = remaining_cross_zip_candidates.groupby("source_row_id_a", as_index=False).agg(possible_successors=("source_row_id_b", "size"))
cross_zip_predecessors = remaining_cross_zip_candidates.groupby("source_row_id_b", as_index=False).agg(possible_predecessors=("source_row_id_a", "size"))
cross_zip_reviewed = remaining_cross_zip_candidates.merge(cross_zip_successors, on="source_row_id_a").merge(cross_zip_predecessors, on="source_row_id_b")
cross_zip_links = cross_zip_reviewed.assign(link_accepted=(cross_zip_reviewed["possible_successors"] == 1) & (cross_zip_reviewed["possible_predecessors"] == 1))
cross_zip_links_set_aside = cross_zip_priority_review.query("same_zip_connection_takes_priority").assign(link_accepted=False)
license_links = pd.concat([same_zip_links, cross_zip_links, cross_zip_links_set_aside], ignore_index=True)
accepted_license_links = license_links.query("link_accepted").sort_values(["license_issue_date_b", "source_row_id_b"])

# Group propagation only collects accepted links; it makes no new matching decisions.
continuation_assignments = accepted_license_links[["source_row_id_a", "source_row_id_b"]].rename(columns={"source_row_id_a": "group_source_row", "source_row_id_b": "source_row_id"})
replacement_assignments = accepted_term_changes[["source_row_id_b", "source_row_id_a"]].rename(columns={"source_row_id_b": "group_source_row", "source_row_id_a": "source_row_id"})
group_assignments = pd.concat([continuation_assignments, replacement_assignments], ignore_index=True)
license_groups_table = licenses_unique[["source_row_id"]].assign(license_group=licenses_unique["source_row_id"])
changed_records = len(license_groups_table)
while changed_records > 0:
    group_lookup = license_groups_table.rename(columns={"source_row_id": "group_source_row", "license_group": "proposed_group"})
    group_updates = group_assignments.merge(group_lookup, on="group_source_row", how="left", validate="many_to_one")
    groups_reviewed = license_groups_table.merge(group_updates[["source_row_id", "proposed_group"]], on="source_row_id", how="left", validate="one_to_one")
    groups_reviewed = groups_reviewed.assign(next_group=groups_reviewed["proposed_group"].fillna(groups_reviewed["license_group"]).astype("int64"))
    changed_records = (groups_reviewed["next_group"] != groups_reviewed["license_group"]).sum()
    license_groups_table = groups_reviewed[["source_row_id", "next_group"]].rename(columns={"next_group": "license_group"})

licenses_grouped = licenses_unique.merge(license_groups_table, on="source_row_id", how="left", validate="one_to_one")
dogs_consolidated = licenses_grouped.sort_values(["license_issue_date", "source_row_id"]).drop_duplicates("license_group")
unique_license_groups = licenses_grouped[license_columns + ["license_group"]]
license_membership = licenses_with_matching_names.merge(unique_license_groups, on=license_columns, how="left", validate="many_to_one")[["source_row_id", "license_group"]]
dogs_prepared = dogs_consolidated[["source_row_id", "name", "sex", "birth_year", "breed", "zipcode"]]
