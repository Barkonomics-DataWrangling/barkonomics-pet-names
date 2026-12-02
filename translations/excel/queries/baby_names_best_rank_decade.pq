let
    HighestRanks = Table.Group(baby_names_rank_by_decade_prepared, {"name"}, {{"rank", each List.Min([rank]), Int64.Type}}),
    Matches = Table.NestedJoin(HighestRanks, {"name", "rank"}, baby_names_rank_by_decade_prepared, {"name", "rank"}, "Matches", JoinKind.Inner),
    AllTiedDecades = Table.ExpandTableColumn(Matches, "Matches", {"decade"}),
    Prepared = Table.SelectColumns(AllTiedDecades, {"name", "decade", "rank"})
in
    Prepared
