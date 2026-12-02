let
    DecadeCounts = Table.Group(baby_names_yearly_prepared, {"name", "decade"}, {{"births", each List.Sum([births]), Int64.Type}}),
    DecadeGroups = Table.Group(DecadeCounts, {"decade"}, {{"Names", each _, type table [name=text, decade=Int64.Type, births=Int64.Type]}}),
    // Sort inside each group; Group By does not promise to preserve an earlier sort.
    SortedGroups = Table.TransformColumns(DecadeGroups, {{"Names", each Table.Sort(_, {{"births", Order.Descending}, {"name", Order.Ascending}})}}),
    RankedGroups = Table.TransformColumns(SortedGroups, {{"Names", each Table.AddIndexColumn(_, "rank", 1, 1, Int64.Type)}}),
    Expanded = Table.ExpandTableColumn(RankedGroups, "Names", {"name", "births", "rank"}),
    Prepared = Table.SelectColumns(Expanded, {"name", "decade", "births", "rank"})
in
    Prepared
