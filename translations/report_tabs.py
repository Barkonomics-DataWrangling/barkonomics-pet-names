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
    source = re.sub(r"<!-- framework-tabs:start -->.*?###### R\n\n(.*?)\n\n###### Python.*?<!-- framework-tabs:end -->", r"\1", source, flags=re.S)
    for label, spec in steps.items():
        pattern = r"```\{r\}\n#\| label: " + re.escape(label) + r"\n.*?\n```"
        match = re.search(pattern, source, flags=re.S)
        if match is None:
            raise ValueError(f"Missing R chunk: {filename}: {label}")
        preceding_r = []
        for preceding_label in spec.get("r_before", []):
            preceding_pattern = r"```\{r\}\n#\| label: " + re.escape(preceding_label) + r"\n.*?\n```"
            preceding = re.search(preceding_pattern, source, flags=re.S)
            if preceding is None:
                raise ValueError(f"Missing preceding R chunk: {filename}: {preceding_label}")
            preceding_r.append(preceding[0])
            source = source[:preceding.start()] + source[preceding.end():].lstrip("\n")
        match = re.search(pattern, source, flags=re.S)
        r_code = "\n\n".join(preceding_r + [match[0]])
        python = python_steps(spec["module"], spec.get("python", []))
        if spec.get("python_lines"):
            first, last = spec["python_lines"]
            python = "\n".join((root / f'translations/python/{spec["module"]}.py').read_text().splitlines()[first - 1:last])
        python = python.strip()
        sql = sql_steps(spec["module"], spec.get("sql", []))
        if spec.get("python_after") and spec.get("show_preview", True):
            python += "\n\nfrom translations.python.display_tables import show_table\nshow_table(" + spec["python_after"] + ")"
        if spec.get("sql_before"):
            sql = spec["sql_before"] + "\n\n" + sql
        sql_preview = spec.get("sql_after", "")
        if not sql_preview and spec.get("sql"):
            sql_preview = f"SELECT * FROM {spec['sql'][-1]} LIMIT 6;"
        if not spec.get("show_preview", True):
            sql_preview = ""
        excel = spec["excel"]
        for screenshot in spec.get("excel_screenshots", []):
            image_path = Path("translations/excel/images") / screenshot["file"]
            if not (root / image_path).is_file():
                raise ValueError(f"Missing Excel screenshot: {image_path}")
            excel += f'\n\n![{screenshot["caption"]}]({image_path.as_posix()})'
        if spec.get("excel_query"):
            excel += "\n\n```powerquery\n" + (root / f'translations/excel/queries/{spec["excel_query"]}.pq').read_text().strip() + "\n```"
        if spec.get("excel_lines"):
            query, first, last = spec["excel_lines"]
            lines = (root / f"translations/excel/queries/{query}.pq").read_text().splitlines()[first - 1:last]
            excel += "\n\n```powerquery\n" + "\n".join(lines) + "\n```"
        if spec.get("excel_preview"):
            preview_path = root / f'translations/excel/previews/{spec["excel_preview"]}.html'
            excel += '\n\n```{=html}\n' + preview_path.read_text() + '\n```'
        tabs = '\n\n'.join([
            '<!-- framework-tabs:start -->', '::: {.panel-tabset group="framework"}',
            '###### R', r_code, '###### Python',
            f'```{{python}}\n#| label: py-{label}\n#| results: asis\n{python.strip()}\n```',
            '###### SQL',
            (f'```{{sql}}\n--| label: sql-{label}\n--| connection: con\n{sql.strip()}\n```' if sql.strip() else ''),
            (f'```{{sql}}\n--| label: sql-preview-{label}\n--| connection: con\n{sql_preview.strip()}\n```' if sql_preview.strip() else ''),
            '###### Excel', excel, ':::', '<!-- framework-tabs:end -->',
        ])
        source = source[:match.start()] + tabs + source[match.end():]
    path.write_text(source)
