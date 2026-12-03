"""Presentation only: show small, scrollable previews without changing data."""
from html import escape
import pandas as pd


def show_table(value, rows=6):
    if isinstance(value, pd.Series):
        value = value.to_frame()
    if isinstance(value, pd.DataFrame):
        print('<div class="framework-table">')
        print(value.head(rows).to_html(index=False, border=0, na_rep="NA"))
        print(f"<p>Showing {min(rows, len(value)):,} of {len(value):,} rows.</p></div>")
    else:
        print(f"<p>{escape(str(value))}</p>")
