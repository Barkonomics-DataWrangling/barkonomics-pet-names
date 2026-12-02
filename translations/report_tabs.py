"""Place translations beside their R operation, taking code from the executable sources."""
import ast
import json
import re
from pathlib import Path

root = Path(__file__).resolve().parents[1]
mapping = json.loads((root / "translations/report_steps.json").read_text())

def python_steps(module, names):
    source = (root / f"translations/python/{module}.py").read_text()
    nodes = {}
    for node in ast.parse(source).body:
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name):
                    nodes[target.id] = ast.get_source_segment(source, node)
        elif isinstance(node, (ast.For, ast.While)):
            nodes[f"line_{node.lineno}"] = ast.get_source_segment(source, node)
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            nodes[f"line_{node.lineno}"] = ast.get_source_segment(source, node)
    return "\n\n".join(nodes[name] for name in names)

def sql_steps(module, names):
    source = (root / f"translations/sql/{module}.sql").read_text()
    statements = {}
    for statement in source.split(";"):
        match = re.search(r"CREATE OR REPLACE TABLE (\w+)", statement)
        if match:
            statements[match[1]] = statement.strip() + ";"
    return "\n\n".join(statements[name] for name in names)

for filename, steps in mapping.items():
    path = root / filename
    source = path.read_text()
    # Recover the unchanged R block when updating an already populated tabset.
    source = re.sub(r"<!-- framework-tabs:start -->.*?(```\{r\}\n.*?\n```).*?<!-- framework-tabs:end -->", r"\1", source, flags=re.S)
    for label, spec in steps.items():
        pattern = r"```\{r\}\n#\| label: " + re.escape(label) + r"\n.*?\n```"
        match = re.search(pattern, source, flags=re.S)
        if match is None:
            raise ValueError(f"Missing R chunk: {filename}: {label}")
        python = python_steps(spec["module"], spec.get("python", []))
        if spec.get("python_lines"):
            first, last = spec["python_lines"]
            python = "\n".join((root / f'translations/python/{spec["module"]}.py').read_text().splitlines()[first - 1:last])
        sql = sql_steps(spec["module"], spec.get("sql", []))
        if spec.get("python_after"):
            python += "\n\n" + spec["python_after"]
        if spec.get("sql_before"):
            sql = spec["sql_before"] + "\n\n" + sql
        if spec.get("sql_after"):
            sql += "\n\n" + spec["sql_after"]
        excel = spec["excel"]
        if spec.get("excel_query"):
            excel += "\n\n```powerquery\n" + (root / f'translations/excel/queries/{spec["excel_query"]}.pq').read_text().strip() + "\n```"
        if spec.get("excel_lines"):
            query, first, last = spec["excel_lines"]
            lines = (root / f"translations/excel/queries/{query}.pq").read_text().splitlines()[first - 1:last]
            excel += "\n\n```powerquery\n" + "\n".join(lines) + "\n```"
        tabs = '\n\n'.join([
            '<!-- framework-tabs:start -->', '::: {.panel-tabset group="framework"}',
            '###### R', match[0], '###### Python',
            f'```{{python}}\n#| label: py-{label}\n{python.strip()}\n```',
            '###### SQL', f'```{{sql}}\n--| label: sql-{label}\n--| connection: con\n{sql.strip()}\n```',
            '###### Excel', excel, ':::', '<!-- framework-tabs:end -->',
        ])
        source = source[:match.start()] + tabs + source[match.end():]
    path.write_text(source)
