"""Export native Power Query results in lossless pages for external verification.

Only original SSA files are read by Excel. R references are read afterward by the separate checker, never by the production queries or this export query.
"""
import argparse
from pathlib import Path
import subprocess
import sys

parser = argparse.ArgumentParser()
parser.add_argument("output", type=Path)
args = parser.parse_args()
root = Path(__file__).resolve().parents[2]
subprocess.run([sys.executable, str(root / "translations/excel/build_query.py"), str(args.output), "--scope", "baby", "--result", "record"], check=True)
source = args.output.read_text().rsplit("    , Result = Outputs", 1)[0].rstrip()
source += r''',
    // Verification-only serialization: no sampling, filtering or aggregation.
    ExportTable = (OutputName as text, Data as table) as table => let
        Columns = Table.ColumnNames(Data),
        Pages = Table.Split(Data, 1000),
        Records = List.Transform(List.Positions(Pages), (Index) => let
            Rows = Table.ToRows(Pages{Index}),
            Json = Json.FromValue([columns=Columns, rows=Rows]),
            Compressed = Binary.Compress(Json, Compression.GZip),
            Encoded = Binary.ToText(Compressed, BinaryEncoding.Base64),
            Checked = if Text.Length(Encoded) > 32000 then error "Verification page exceeds Excel cell capacity" else Encoded
        in [output=OutputName, part=Index, row_count=List.Count(Rows), gzip_base64=Checked])
    in Table.FromRecords(Records),
    ReferenceNames = List.RemoveItems(Record.FieldNames(Outputs), {"baby_checks"}),
    Exports = List.Transform(ReferenceNames, each ExportTable(_, Record.Field(Outputs, _))),
    Export = Table.Combine(Exports)
in
    Export
'''
args.output.write_text(source)
print(args.output)
