let
    WeightedYears = Table.AddColumn(baby_names_yearly_prepared, "birth_year_total", each [year] * [births], Int64.Type),
    Totals = Table.Group(WeightedYears, {"name"}, {{"birth_year_total", each List.Sum([birth_year_total]), Int64.Type}, {"total_births", each List.Sum([births]), Int64.Type}}),
    AverageYear = Table.AddColumn(Totals, "average_birth_year", each [birth_year_total] / [total_births], type number),
    Prepared = Table.SelectColumns(AverageYear, {"name", "average_birth_year"})
in
    Prepared
