let
    SavedResults = Excel.CurrentWorkbook(){[Name="analysis_verification_export"]}[Content],
    SelectedResult = Table.SelectRows(SavedResults, each [output] = "income_group_average_years"),
    OrderedPages = Table.Sort(SelectedResult, {{"part", Order.Ascending}}),
    DecodedPages = List.Transform(OrderedPages[gzip_base64], each Json.Document(Binary.Decompress(Binary.FromText(_, BinaryEncoding.Base64), Compression.GZip))),
    SavedRows = List.Combine(List.Transform(DecodedPages, each [rows])),
    Result = Table.FromRows(SavedRows, DecodedPages{0}[columns]),
    Types = Table.TransformColumnTypes(Result, {{"income_group", type text}, {"dogs_with_average_year", Int64.Type}, {"mean_baby_birth_year", type number}, {"lower_quartile_year", type number}, {"upper_quartile_year", type number}})
in
    Types
