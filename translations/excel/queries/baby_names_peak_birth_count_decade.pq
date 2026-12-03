let
    PeakCounts = Table.Group(baby_names_rank_by_decade_prepared, {"name"}, {{"births", each List.Max([births]), Int64.Type}}),
    Matches = Table.NestedJoin(PeakCounts, {"name", "births"}, baby_names_rank_by_decade_prepared, {"name", "births"}, "Matches", JoinKind.Inner),
    AllTiedDecades = Table.ExpandTableColumn(Matches, "Matches", {"decade"}, {"peak_birth_count_decade"}),
    Named = Table.RenameColumns(AllTiedDecades, {{"births", "peak_birth_count"}}),
    Prepared = Table.SelectColumns(Named, {"name", "peak_birth_count_decade", "peak_birth_count"})
in
    Prepared
