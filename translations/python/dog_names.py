"""License preparation: consecutive date comparisons and forward-filled group numbers."""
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
# Compare only consecutive records within matching characteristics.
licenses_sorted = licenses_unique.sort_values(["license_issue_date", "source_row_id"])
previous_licenses = licenses_sorted.groupby(identity_columns, dropna=False)[["source_row_id", "zipcode", "license_issue_date", "license_expiry_date"]].shift(1)
consecutive_licenses = licenses_sorted.assign(
    previous_source_row_id=previous_licenses["source_row_id"],
    previous_zipcode=previous_licenses["zipcode"],
    previous_issue_date=previous_licenses["license_issue_date"],
    previous_expiry_date=previous_licenses["license_expiry_date"],
)
license_connections = consecutive_licenses.assign(
    days_between_issues=(consecutive_licenses["license_issue_date"] - consecutive_licenses["previous_issue_date"]) / pd.Timedelta(days=1),
    days_from_expiry=(consecutive_licenses["license_issue_date"] - consecutive_licenses["previous_expiry_date"]) / pd.Timedelta(days=1),
)
license_connections["renewal_window_days"] = license_connections["zipcode"].eq(license_connections["previous_zipcode"]).map({True: 30, False: 7})
license_connections.loc[license_connections["zipcode"].isna() | license_connections["previous_zipcode"].isna(), "renewal_window_days"] = float("nan")
is_expiry_change = (
    license_connections["days_between_issues"].gt(0) & license_connections["days_between_issues"].le(14)
    & license_connections["zipcode"].eq(license_connections["previous_zipcode"])
    & license_connections["license_expiry_date"].ne(license_connections["previous_expiry_date"])
).fillna(False)
is_renewal = (
    license_connections["days_between_issues"].gt(0)
    & license_connections["license_expiry_date"].gt(license_connections["previous_expiry_date"])
    & license_connections["days_from_expiry"].abs().le(license_connections["renewal_window_days"])
).fillna(False)
license_connections["connection_reason"] = "New estimated dog"
license_connections.loc[is_renewal, "connection_reason"] = "Renewal"
license_connections.loc[is_expiry_change, "connection_reason"] = "Closely issued expiry change"
licenses_grouped = license_connections.assign(license_group=license_connections["source_row_id"].where(license_connections["connection_reason"].eq("New estimated dog")))
licenses_grouped["license_group"] = licenses_grouped.groupby(identity_columns, dropna=False)["license_group"].ffill().astype("int64")
license_groups_table = licenses_grouped[["source_row_id", "license_group"]]

dogs_consolidated = licenses_grouped.sort_values(["license_issue_date", "source_row_id"]).drop_duplicates("license_group")
unique_license_groups = licenses_grouped[license_columns + ["license_group"]]
license_membership = licenses_with_matching_names.merge(unique_license_groups, on=license_columns, how="left", validate="many_to_one")[["source_row_id", "license_group"]]
dogs_prepared = dogs_consolidated[["source_row_id", "name", "sex", "birth_year", "breed", "zipcode"]]
