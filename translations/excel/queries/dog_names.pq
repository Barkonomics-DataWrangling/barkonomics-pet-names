let
    Raw = Csv.Document(File.Contents(ProjectFolder & "/data/raw/nyc-dogs-2024.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Raw, [PromoteAllScalars=true]),
    Trimmed = Table.TransformColumns(Headers, List.Transform(Table.ColumnNames(Headers), each {_, Text.Trim, type text})),
    Missing = Table.ReplaceValue(Table.ReplaceValue(Trimmed, "", null, Replacer.ReplaceValue, Table.ColumnNames(Trimmed)), "NA", null, Replacer.ReplaceValue, Table.ColumnNames(Trimmed)),
    Numbered = Table.AddIndexColumn(Missing, "source_row_id", 1, 1, Int64.Type),
    Renamed = Table.RenameColumns(Numbered, {{"animalname", "name"}, {"animalgender", "sex"}, {"animalbirth", "birth_year"}, {"breedname", "breed"}, {"licenseissueddate", "license_issue_date"}, {"licenseexpireddate", "license_expiry_date"}}),
    Typed = Table.TransformColumnTypes(Renamed, {{"birth_year", Int64.Type}, {"license_issue_date", type datetime}, {"license_expiry_date", type datetime}}, "en-US"),
    Named = Table.SelectRows(Typed, each [name] <> null and not List.Contains({"UNKNOWN", "NAME NOT PROVIDED", "NONE", "NA", ".", "NONAME"}, [name])),
    WithAge = Table.AddColumn(Named, "age_at_issue", each Date.Year([license_issue_date]) - [birth_year], Int64.Type),
    Eligible = Table.SelectRows(WithAge, each [age_at_issue] <> null and [age_at_issue] >= 0 and [age_at_issue] <= 25),
    Formatted = Table.TransformColumns(Eligible, {{"name", each Text.Remove(Text.Upper(_), {" ", "-", "#(tab)", "#(cr)", "#(lf)"}), type text}}),
    Identity = {"name", "sex", "birth_year", "breed"},
    LicenseFields = Identity & {"zipcode", "license_issue_date", "license_expiry_date"},
    // Buffer the source order so Remove Duplicates retains the first original record.
    DistinctLicenses = Table.Buffer(Table.Distinct(Table.Buffer(Formatted), LicenseFields)),
    Sorted = Table.Buffer(Table.Sort(DistinctLicenses, {{"name", Order.Ascending}, {"sex", Order.Ascending}, {"birth_year", Order.Ascending}, {"breed", Order.Ascending}, {"license_issue_date", Order.Ascending}, {"source_row_id", Order.Ascending}})),
    PreviousFields = Identity & {"source_row_id", "zipcode", "license_issue_date", "license_expiry_date"},
    PreviousColumns = List.Transform(PreviousFields, each {null} & List.RemoveLastN(Table.Column(Sorted, _), 1)),
    PreviousNames = List.Transform(PreviousFields, each "previous_" & _),
    WithPrevious = Table.FromColumns(Table.ToColumns(Sorted) & PreviousColumns, Table.ColumnNames(Sorted) & PreviousNames),
    IssueGaps = Table.AddColumn(WithPrevious, "days_between_issues", each if [previous_license_issue_date] = null then null else Duration.TotalDays([license_issue_date] - [previous_license_issue_date])),
    ExpiryGaps = Table.AddColumn(IssueGaps, "days_from_expiry", each if [previous_license_expiry_date] = null then null else Duration.TotalDays([license_issue_date] - [previous_license_expiry_date])),
    Windows = Table.AddColumn(ExpiryGaps, "renewal_window_days", each if [zipcode] = null or [previous_zipcode] = null then null else if [zipcode] = [previous_zipcode] then 30 else 7),
    Decisions = Table.AddColumn(Windows, "connection_reason", each
        if [previous_source_row_id] = null or [name] <> [previous_name] or [sex] <> [previous_sex] or [birth_year] <> [previous_birth_year] or [breed] <> [previous_breed] then "New estimated dog"
        else if [days_between_issues] = null or [days_between_issues] <= 0 then "New estimated dog"
        else if [zipcode] <> null and [zipcode] = [previous_zipcode] and [days_between_issues] <= 14 and [license_expiry_date] <> [previous_license_expiry_date] then "Closely issued expiry change"
        else if [renewal_window_days] <> null and [license_expiry_date] > [previous_license_expiry_date] and Number.Abs([days_from_expiry]) <= [renewal_window_days] then "Renewal"
        else "New estimated dog"),
    Starts = Table.AddColumn(Decisions, "license_group", each if [connection_reason] = "New estimated dog" then [source_row_id] else null, Int64.Type),
    Grouped = Table.Buffer(Table.FillDown(Starts, {"license_group"})),
    FinalGroups = Table.SelectColumns(Grouped, {"source_row_id", "license_group"}),
    Earliest = Table.Distinct(Table.Buffer(Table.Sort(Grouped, {{"license_issue_date", Order.Ascending}, {"source_row_id", Order.Ascending}})), {"license_group"}),
    Prepared = Table.SelectColumns(Earliest, {"source_row_id", "name", "sex", "birth_year", "breed", "zipcode"}),
    Correspondence = Table.NestedJoin(Formatted, LicenseFields, Grouped, LicenseFields, "Group", JoinKind.LeftOuter),
    Membership = Table.SelectColumns(Table.ExpandTableColumn(Correspondence, "Group", {"license_group"}), {"source_row_id", "license_group"})
in
    [dogs_prepared=Prepared, license_membership=Membership, license_groups_table=FinalGroups]
