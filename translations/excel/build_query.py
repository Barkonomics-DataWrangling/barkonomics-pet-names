"""Assemble reviewed M sources for pasting into Excel's Advanced Editor."""
import argparse
import json
import re
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("output", type=Path)
parser.add_argument("--result", default="baby_checks")
parser.add_argument("--scope", choices=["baby", "dog", "income", "all"], default="all")
args = parser.parse_args()
root = Path(__file__).resolve().parents[2]
queries = root / "translations/excel/queries"

def source_expression(name):
    expression = (queries / f"{name}.pq").read_text().strip()
    # Use literal paths to avoid parameter-based source discovery during native Mac verification.
    expression = expression.replace("Folder.Files(SourceFolder)", f"Folder.Files({json.dumps(str(root / 'data/raw/ssa'))})")
    expression = re.sub(r'ProjectFolder & "([^"]+)"', lambda match: json.dumps(str(root) + match[1]), expression)
    return expression
if args.scope in {"dog", "income"}:
    query_name = "dog_names" if args.scope == "dog" else "zip_income"
    expression = source_expression(query_name)
    if args.scope == "dog" and args.result != "record":
        result = "dogs_prepared" if args.result == "baby_checks" else args.result
        output_steps = {
            "dogs_prepared": "Prepared", "license_membership": "Membership",
            "license_groups_table": "FinalGroups", "accepted_term_changes": "AcceptedRevisions",
            "accepted_license_links": "AcceptedLinks",
        }
        # Keep every named transformation visible in Excel's Applied Steps pane.
        expression = expression.rsplit("\nin\n", 1)[0] + "\nin\n    " + output_steps[result]
    args.output.write_text(expression + "\n")
    print(args.output)
    raise SystemExit(0)

baby_names = [
    "baby_names_yearly_prepared", "baby_names_rank_by_decade_prepared",
    "baby_names_top100_by_decade_prepared", "all_distinct_baby_names",
    "baby_names_peak_birth_count_decade", "baby_names_best_rank_decade",
    "baby_names_average_birth_year",
]
parts = ["let", f"    ProjectFolder = {json.dumps(str(root))},", '    SourceFolder = ProjectFolder & "/data/raw/ssa",']
for name in baby_names:
    expression = source_expression(name)
    buffer = "Table.Buffer" if name in baby_names[:2] else ""
    parts.append(f"    {name} = {buffer}(\n{expression}\n    ),")
for name in (["dog_names", "zip_income"] if args.scope == "all" else []):
    expression = source_expression(name)
    parts.append(f"    {name} = (\n{expression}\n    ),")
if args.scope == "all":
    parts.append("    dogs_prepared = dog_names[dogs_prepared],")
for name in (["dogs_with_baby_name_measures", "final_analysis"] if args.scope == "all" else []):
    expression = source_expression(name)
    parts.append(f"    {name} = (\n{expression}\n    ),")
checks = ",\n".join(f'        {{"{name}", Table.RowCount({name})}}' for name in baby_names)
parts.append('    baby_checks = #table({"output", "rows"}, {\n' + checks + "\n    }),")
output_names = baby_names + ["baby_checks"]
if args.scope == "all":
    output_names += ["zip_income", "dogs_with_baby_name_measures"]
outputs = ", ".join(f"{name}={name}" for name in output_names)
parts.append("    Outputs = " + ("Record.Combine({dog_names, final_analysis, [" + outputs + "]})" if args.scope == "all" else "[" + outputs + "]"))
parts.append("    , Result = Outputs" if args.result == "record" else f"    , Result = Outputs[{args.result}]")
parts.extend(["in", "    Result"])
args.output.write_text("\n".join(parts) + "\n")
print(args.output)
