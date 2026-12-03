"""Build a native Power Query comparison; R CSVs are verification inputs only."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

parser = argparse.ArgumentParser()
parser.add_argument("reference_directory", type=Path)
parser.add_argument("output", type=Path)
args = parser.parse_args()
root = Path(__file__).resolve().parents[2]
subprocess.run([sys.executable, str(root / "translations/excel/build_query.py"), str(args.output), "--scope", "baby", "--result", "record"], check=True)
source = args.output.read_text()
validation = r'''
    ReadReference = (Path as text) as table => Table.PromoteHeaders(Csv.Document(File.Contents(Path), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]), [PromoteAllScalars=true]),
    // Compare row multiplicities as well as values; sorting alone cannot reveal a dropped duplicate.
    CompareExact = (Actual as table, Expected as table) as record => let
        Columns = Table.ColumnNames(Expected),
        ActualText = Table.TransformColumns(Table.SelectColumns(Actual, Columns), List.Transform(Columns, each {_, each Text.From(_, "en-US"), type text})),
        ActualCounts = Table.Group(ActualText, Columns, {{"actual_count", each Table.RowCount(_), Int64.Type}}),
        ExpectedCounts = Table.Group(Expected, Columns, {{"expected_count", each Table.RowCount(_), Int64.Type}}),
        Joined = Table.NestedJoin(ActualCounts, Columns, ExpectedCounts, Columns, "Expected", JoinKind.LeftOuter),
        Expanded = Table.ExpandTableColumn(Joined, "Expected", {"expected_count"}),
        Changed = Table.RowCount(Table.SelectRows(Expanded, each [expected_count] = null or [actual_count] <> [expected_count])),
        Missing = Table.RowCount(Table.NestedJoin(ExpectedCounts, Columns, ActualCounts, Columns, "Actual", JoinKind.LeftAnti))
    in [actual_rows=Table.RowCount(Actual), expected_rows=Table.RowCount(Expected), mismatched_keys=Changed + Missing],
    CompareAverage = (Actual as table, ExpectedText as table) as record => let
        Expected = Table.TransformColumnTypes(ExpectedText, {{"average_birth_year", type number}}, "en-US"),
        Joined = Table.NestedJoin(Actual, "name", Expected, "name", "Expected", JoinKind.LeftOuter),
        Expanded = Table.ExpandTableColumn(Joined, "Expected", {"average_birth_year"}, {"expected_year"}),
        Changed = Table.RowCount(Table.SelectRows(Expanded, each [expected_year] = null or Number.Abs([average_birth_year] - [expected_year]) > 0.000000001)),
        Missing = Table.RowCount(Table.NestedJoin(Expected, "name", Actual, "name", "Actual", JoinKind.LeftAnti))
    in [actual_rows=Table.RowCount(Actual), expected_rows=Table.RowCount(Expected), mismatched_keys=Changed + Missing],
'''
names = ["baby_names_yearly_prepared", "baby_names_rank_by_decade_prepared", "baby_names_top100_by_decade_prepared", "all_distinct_baby_names", "baby_names_peak_birth_count_decade", "baby_names_best_rank_decade", "baby_names_average_birth_year"]
records = []
for name in names:
    path = args.reference_directory.resolve() / f"r_{name}.csv"
    if not path.is_file():
        raise FileNotFoundError(path)
    compare = "CompareAverage" if name.endswith("average_birth_year") else "CompareExact"
    records.append(f'Record.Combine({{[output="{name}"], {compare}({name}, ReadReference({json.dumps(str(path))}))}})')
validation += '    Validation = Table.FromRecords({\n        ' + ',\n        '.join(records) + '\n    })\nin\n    Validation\n'
source = source.rsplit('    , Result = Outputs', 1)[0].rstrip() + ',\n' + validation
args.output.write_text(source)
print(args.output)
