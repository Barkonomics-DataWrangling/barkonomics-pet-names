let
    Names = Table.SelectColumns(baby_names_yearly_prepared, {"name"}),
    Prepared = Table.Distinct(Names)
in
    Prepared
