let
    Selected = Table.SelectRows(baby_names_rank_by_decade_prepared, each [rank] <= 100),
    Prepared = Table.SelectColumns(Selected, {"decade", "name"})
in
    Prepared
