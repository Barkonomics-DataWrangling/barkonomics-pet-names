"""Independent ZIP-to-income preparation from the saved workbook and Census JSON."""
import json
import pandas as pd

zip_crosswalk = pd.read_excel(
    "data/raw/ZIPCodetoZCTACrosswalk2024UDS.xlsx", sheet_name="ZiptoZCTA", dtype="str", keep_default_na=False,
).rename(columns={"ZIP_CODE": "zipcode", "PO_NAME": "post_office", "STATE": "state", "ZCTA": "zcta", "ZIP_JOIN_TYPE": "zip_join_type"})
zip_crosswalk = zip_crosswalk.replace("", pd.NA)
nyc_prefixes = pd.DataFrame([
    ["100", "Manhattan"], ["101", "Manhattan"], ["102", "Manhattan"],
    ["103", "Staten Island"], ["104", "Bronx"], ["111", "Queens"],
    ["112", "Brooklyn"], ["113", "Queens"], ["114", "Queens"], ["116", "Queens"],
], columns=["zip_prefix", "borough"])
zip_with_prefixes = zip_crosswalk.assign(zip_prefix=zip_crosswalk["zipcode"].str[:3])
zip_with_boroughs = zip_with_prefixes.merge(nyc_prefixes, on="zip_prefix", how="left", validate="many_to_one")
zip_with_boroughs.loc[zip_with_boroughs["zipcode"].isin(["11004", "11005"]), "borough"] = "Queens"
zip_areas = zip_with_boroughs.assign(in_nyc=zip_with_boroughs["borough"].notna())

with open("data/raw/acs5_2024_b19013_zcta.json") as source:
    income_raw = json.load(source)
income_records = pd.DataFrame(income_raw[1:], columns=income_raw[0])
income_fields = income_records.rename(columns={"zip code tabulation area": "zcta", "B19013_001E": "income", "B19013_001M": "income_margin_of_error"})[["zcta", "income", "income_margin_of_error"]]
income_numbers = income_fields.assign(income=pd.to_numeric(income_fields["income"]), income_margin_of_error=pd.to_numeric(income_fields["income_margin_of_error"]))
income_with_status = income_numbers.assign(income_status="estimate")
income_with_status.loc[income_with_status["income"] < 0, "income_status"] = "no estimate"
income_with_status.loc[income_with_status["income"] == 250001, "income_status"] = "$250,000 or more"
income_clean = income_with_status.copy()
income_clean.loc[income_clean["income_status"] != "estimate", "income"] = float("nan")
income_clean.loc[income_clean["income_margin_of_error"] < 0, "income_margin_of_error"] = float("nan")
income_standard_errors = income_clean.assign(income_standard_error=income_clean["income_margin_of_error"] / 1.645)
income_with_precision = income_standard_errors.assign(income_cv=income_standard_errors["income_standard_error"] / income_standard_errors["income"])
area_income = income_with_precision.assign(income_reliability="unreliable").drop(columns="income_standard_error")
area_income.loc[area_income["income_cv"] < 0.30, "income_reliability"] = "use with care"
area_income.loc[area_income["income_cv"] < 0.15, "income_reliability"] = "reliable"
area_income.loc[area_income["income_cv"].isna(), "income_reliability"] = "cannot calculate"
area_income_grouped = area_income.assign(income_group=pd.Series(pd.NA, index=area_income.index, dtype="object"))
area_income_grouped.loc[area_income_grouped["income"] < 50000, "income_group"] = "Under $50,000"
area_income_grouped.loc[area_income_grouped["income"].between(50000, 100000, inclusive="left"), "income_group"] = "$50,000–under $100,000"
area_income_grouped.loc[area_income_grouped["income"].between(100000, 150000, inclusive="left"), "income_group"] = "$100,000–under $150,000"
area_income_grouped.loc[(area_income_grouped["income"] >= 150000) | (area_income_grouped["income_status"] == "$250,000 or more"), "income_group"] = "$150,000 or more"
zip_income = zip_areas.merge(area_income_grouped, on="zcta", how="left", validate="many_to_one")[["zipcode", "zcta", "borough", "in_nyc", "income", "income_margin_of_error", "income_status", "income_group", "income_cv", "income_reliability"]]
