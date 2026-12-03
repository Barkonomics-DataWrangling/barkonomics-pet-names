// Parameter SourceFolder points to this checkout's data/raw/ssa folder.
let
    Source = Folder.Files(SourceFolder),
    AnnualFiles = Table.SelectRows(Source, each Text.StartsWith([Name], "yob") and [Extension] = ".txt"),
    WithYearText = Table.AddColumn(AnnualFiles, "year", each Text.Middle([Name], 3, 4), type text),
    WithYear = Table.TransformColumnTypes(WithYearText, {{"year", Int64.Type}}),
    SelectedYears = Table.SelectRows(WithYear, each [year] >= 1880 and [year] <= 2019),
    WithRows = Table.AddColumn(SelectedYears, "Rows", each Csv.Document([Content], [Delimiter=",", Columns=3, Encoding=65001, QuoteStyle=QuoteStyle.Csv])),
    FileRows = Table.SelectColumns(WithRows, {"year", "Rows"}),
    Expanded = Table.ExpandTableColumn(FileRows, "Rows", {"Column1", "Column2", "Column3"}, {"name", "sex", "births"}),
    Typed = Table.TransformColumnTypes(Expanded, {{"name", type text}, {"sex", type text}, {"births", Int64.Type}}),
    WithDecade = Table.AddColumn(Typed, "decade", each Number.IntegerDivide([year], 10) * 10, Int64.Type),
    Uppercase = Table.TransformColumns(WithDecade, {{"name", Text.Upper, type text}}),
    // SSA snapshot names contain no non-ASCII whitespace; remove space, tab, CR, LF and hyphen explicitly.
    Formatted = Table.TransformColumns(Uppercase, {{"name", each Text.Remove(_, {" ", "-", "#(tab)", "#(cr)", "#(lf)"}), type text}}),
    Prepared = Table.SelectColumns(Formatted, {"name", "sex", "year", "decade", "births"})
in
    Prepared
