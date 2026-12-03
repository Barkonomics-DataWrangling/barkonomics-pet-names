"""Export small HTML previews of saved native Excel results; never rewrite the workbook."""
import base64
import gzip
import json
from html import escape
from pathlib import Path

import openpyxl
import pandas as pd

root = Path(__file__).resolve().parents[2]
workbook = openpyxl.load_workbook(root / 'translations/excel/Barkonomics-translations.xlsx', read_only=True, data_only=True)
previews = {}
for sheet in ['analysis_verification_export', 'baby_verification_export']:
    for output, part, row_count, payload in workbook[sheet].iter_rows(min_row=2, values_only=True):
        entry = previews.setdefault(output, {'count': 0, 'rows': [], 'columns': []})
        entry['count'] += row_count
        if len(entry['rows']) < 6:
            page = json.loads(gzip.decompress(base64.b64decode(payload)))
            entry['columns'] = page['columns']
            entry['rows'].extend(page['rows'][:6 - len(entry['rows'])])
for name in ['dogs_prepared', 'zip_income', 'license_membership', 'income_year_summary', 'top100_chart']:
    sheet = workbook[name]
    records = sheet.iter_rows(values_only=True)
    columns = next(records)
    rows = []
    for row in records:
        rows.append(row)
        if len(rows) == 6:
            break
    previews[name] = {'count': sheet.max_row - 1, 'rows': rows, 'columns': columns}
folder = root / 'translations/excel/previews'
folder.mkdir(exist_ok=True)
for name, entry in previews.items():
    data = pd.DataFrame(entry['rows'], columns=entry['columns'])
    html = '<div class="framework-table">\n'
    html += data.to_html(index=False, border=0, na_rep='NA')
    html += f'<p>Saved native Excel result: <code>{escape(name)}</code>. Showing {len(data):,} of {entry["count"]:,} rows.</p></div>\n'
    (folder / f'{name}.html').write_text(html)
print(f'Exported {len(previews)} native-result previews.')
