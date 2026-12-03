"""Run from the repository root; each named table remains available for inspection."""
import pandas as pd

# Read the 140 complete years, retaining source paths until year extraction.
ssa_years = range(1880, 2020)
ssa_file_paths = [f"data/raw/ssa/yob{year}.txt" for year in ssa_years]
ssa_annual_files = []
for source_file in ssa_file_paths:
    annual_names = pd.read_csv(
        source_file, header=None, names=["name", "sex", "births"],
        dtype={"name": "str", "sex": "str", "births": "int64"},
        keep_default_na=False,
    )
    annual_names = annual_names.assign(source_file=source_file)
    ssa_annual_files.append(annual_names)
ssa_raw = pd.concat(ssa_annual_files, ignore_index=True)

ssa_with_year_text = ssa_raw.assign(
    year=ssa_raw["source_file"].str.extract(r"yob([0-9]{4})", expand=False)
)
ssa_with_years = ssa_with_year_text.assign(year=ssa_with_year_text["year"].astype("int64"))
ssa_with_decades = (
    ssa_with_years.assign(decade=(ssa_with_years["year"] // 10) * 10)
    .filter(items=["name", "sex", "year", "decade", "births"])
)
baby_names_uppercase = ssa_with_decades.assign(name=ssa_with_decades["name"].str.upper())
baby_names_yearly_prepared = baby_names_uppercase.assign(
    name=baby_names_uppercase["name"].str.replace(r"[\s-]", "", regex=True)
)

ssa_decade_counts = (
    baby_names_yearly_prepared.groupby(["name", "decade"], as_index=False)
    .agg(births=("births", "sum"))
)
ssa_decades_sorted = ssa_decade_counts.sort_values(
    ["decade", "births", "name"], ascending=[True, False, True]
)
# cumcount starts at zero and restarts for each decade; add one for ranks 1, 2, ... .
ssa_decade_positions = ssa_decades_sorted.groupby("decade").cumcount() + 1
baby_names_rank_by_decade_prepared = ssa_decades_sorted.assign(rank=ssa_decade_positions)
baby_names_top100_by_decade_prepared = (
    baby_names_rank_by_decade_prepared.query("rank <= 100")
    .filter(items=["decade", "name"])
)
all_distinct_baby_names = baby_names_yearly_prepared.filter(items=["name"]).drop_duplicates()

baby_name_peak_counts = ssa_decade_counts.groupby("name", as_index=False).agg(births=("births", "max"))
baby_names_peak_birth_count_decade = (
    ssa_decade_counts.merge(baby_name_peak_counts, on=["name", "births"], validate="many_to_one")
    .rename(columns={"decade": "peak_birth_count_decade", "births": "peak_birth_count"})
)
baby_name_highest_ranks = (
    baby_names_rank_by_decade_prepared.groupby("name", as_index=False).agg(rank=("rank", "min"))
)
baby_names_best_rank_decade = (
    baby_names_rank_by_decade_prepared.merge(baby_name_highest_ranks, on=["name", "rank"], validate="many_to_one")
    .filter(items=["name", "decade", "rank"])
)

baby_names_weighted_years = baby_names_yearly_prepared.assign(
    birth_year_total=baby_names_yearly_prepared["year"] * baby_names_yearly_prepared["births"]
)
baby_names_year_totals = (
    baby_names_weighted_years.groupby("name", as_index=False)
    .agg(birth_year_total=("birth_year_total", "sum"), total_births=("births", "sum"))
)
baby_names_average_birth_year = (
    baby_names_year_totals.assign(
        average_birth_year=baby_names_year_totals["birth_year_total"] / baby_names_year_totals["total_births"]
    ).filter(items=["name", "average_birth_year"])
)
