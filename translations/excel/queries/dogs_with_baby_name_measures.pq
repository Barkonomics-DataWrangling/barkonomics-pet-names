let
    Recognition = Table.AddColumn(all_distinct_baby_names, "name_appears_in_ssa", each true, type logical),
    NameLookup = Table.NestedJoin(dogs_prepared, "name", Recognition, "name", "Recognition", JoinKind.LeftOuter),
    WithRecognition = Table.ExpandTableColumn(NameLookup, "Recognition", {"name_appears_in_ssa"}),
    Recognized = Table.ReplaceValue(WithRecognition, null, false, Replacer.ReplaceValue, {"name_appears_in_ssa"}),
    Top100Lists = Table.Group(baby_names_top100_by_decade_prepared, {"name"}, {{"top100_decades", each List.Sort([decade]), type list}}),
    Top100Lookup = Table.NestedJoin(Recognized, "name", Top100Lists, "name", "Top100", JoinKind.LeftOuter),
    WithTop100 = Table.ExpandTableColumn(Top100Lookup, "Top100", {"top100_decades"}),
    PeakLists = Table.Group(baby_names_peak_birth_count_decade, {"name"}, {{"peak_birth_count_decades", each List.Sort([peak_birth_count_decade]), type list}}),
    PeakLookup = Table.NestedJoin(WithTop100, "name", PeakLists, "name", "Peaks", JoinKind.LeftOuter),
    WithPeaks = Table.ExpandTableColumn(PeakLookup, "Peaks", {"peak_birth_count_decades"}),
    RankLists = Table.Group(baby_names_best_rank_decade, {"name"}, {{"best_rank_decades", each List.Sort([decade]), type list}}),
    RankLookup = Table.NestedJoin(WithPeaks, "name", RankLists, "name", "Ranks", JoinKind.LeftOuter),
    WithRanks = Table.ExpandTableColumn(RankLookup, "Ranks", {"best_rank_decades"}),
    AverageLookup = Table.NestedJoin(WithRanks, "name", baby_names_average_birth_year, "name", "Average", JoinKind.LeftOuter),
    Prepared = Table.ExpandTableColumn(AverageLookup, "Average", {"average_birth_year"}, {"average_baby_birth_year"})
in
    Prepared
