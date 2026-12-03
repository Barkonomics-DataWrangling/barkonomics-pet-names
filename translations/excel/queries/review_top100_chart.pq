let
    SavedResults = Excel.CurrentWorkbook(){[Name="analysis_verification_export"]}[Content],
    SelectedResult = Table.SelectRows(SavedResults, each [output] = "income_group_decade_shares"),
    OrderedPages = Table.Sort(SelectedResult, {{"part", Order.Ascending}}),
    DecodedPages = List.Transform(OrderedPages[gzip_base64], each Json.Document(Binary.Decompress(Binary.FromText(_, BinaryEncoding.Base64), Compression.GZip))),
    SavedRows = List.Combine(List.Transform(DecodedPages, each [rows])),
    Result = Table.FromRows(SavedRows, DecodedPages{0}[columns]),
    ChartColumns = Table.SelectColumns(Result, {"decade", "income_group", "share_with_top100_name"}),
    Bands = {"Under $50,000", "$50,000–under $100,000", "$100,000–under $150,000", "$150,000 or more"},
    Wide = Table.Pivot(ChartColumns, Bands, "income_group", "share_with_top100_name"),
    Sorted = Table.Sort(Wide, {{"decade", Order.Ascending}}),
    Types = Table.TransformColumnTypes(Sorted, {{"decade", Int64.Type}} & List.Transform(Bands, each {_, type number}))
in
    Types
