"""Run unchanged matching/analysis M against verified native workbook preparation outputs.

This verification query reads Excel tables, never R reference files. Baby tables are decoded from the lossless native preparation export. It checks composition separately from the already verified source-preparation queries.
"""
import argparse
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("output", type=Path)
args = parser.parse_args()
root = Path(__file__).resolve().parents[2]
queries = root / "translations/excel/queries"
source = '''let
    SavedTables = Excel.CurrentWorkbook(),
    BabyPages = Table.Buffer(SavedTables{[Name="baby_verification_export"]}[Content]),
    ReadBaby = (Name as text) as table => let
        Pages = Table.Sort(Table.SelectRows(BabyPages, each [output] = Name), {{"part", Order.Ascending}}),
        Decoded = List.Transform(Pages[gzip_base64], each Json.Document(Binary.Decompress(Binary.FromText(_, BinaryEncoding.Base64), Compression.GZip))),
        Rows = List.Combine(List.Transform(Decoded, each [rows]))
    in Table.Buffer(Table.FromRows(Rows, Decoded{0}[columns])),
    dogs_prepared = Table.Buffer(SavedTables{[Name="dogs_prepared"]}[Content]),
    zip_income = Table.Buffer(SavedTables{[Name="zip_income"]}[Content]),
'''
names = ["all_distinct_baby_names", "baby_names_top100_by_decade_prepared", "baby_names_peak_birth_count_decade", "baby_names_best_rank_decade", "baby_names_average_birth_year"]
for name in names:
    source += f'    {name} = ReadBaby("{name}"),\n'
for name in ["dogs_with_baby_name_measures", "final_analysis"]:
    expression = (queries / f"{name}.pq").read_text().strip()
    buffer = "Table.Buffer" if name == "dogs_with_baby_name_measures" else ""
    source += f"    {name} = {buffer}(\n{expression}\n    ),\n"
source += '''    Outputs = Record.Combine({final_analysis, [dogs_with_baby_name_measures=dogs_with_baby_name_measures, zip_income=zip_income]}),
    ExportTable = (Name as text, Value as any) as table => let
        Data = if Value.Is(Value, type table) then Value else #table({"value"}, {{Value}}),
        Columns = Table.ColumnNames(Data),
        Pages = Table.Split(Data, 250),
        Records = List.Transform(Pages, (Page) => let
            Rows = Table.ToRows(Page),
            Json = Json.FromValue([columns=Columns, rows=Rows]),
            Encoded = Binary.ToText(Binary.Compress(Json, Compression.GZip), BinaryEncoding.Base64),
            Checked = if Text.Length(Encoded) > 32000 then error "Verification page exceeds Excel cell capacity" else Encoded
        in [output=Name, row_count=List.Count(Rows), gzip_base64=Checked]),
        Indexed = Table.AddIndexColumn(Table.FromRecords(Records), "part", 0, 1)
    in Table.ReorderColumns(Indexed, {"output", "part", "row_count", "gzip_base64"}),
    Exports = List.Transform(Record.FieldNames(Outputs), each ExportTable(_, Record.Field(Outputs, _))),
    Export = Table.Combine(Exports)
in
    Export
'''
args.output.write_text(source)
print(args.output)
