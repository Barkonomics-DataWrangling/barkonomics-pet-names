# Framework translations
Run commands from the repository root. The R notebooks remain the reference implementation. Translation work is isolated in PR #15; this directory does not record collaborator acceptance of the shared analysis.

## Baby-name preparation
`python/baby_names.py` reads the saved annual files and leaves named intermediate and output dataframes available for inspection. It uses pandas; it does not import R-prepared tables. Run it with `python translations/python/baby_names.py`, or execute its sections in a Python notebook. The dataframe operations currently work with pandas 2.2 and later; report assembly will use the course's pandas 3 environment.

`sql/baby_names.sql` reads the saved files directly in DuckDB. Execute the statements in order from the repository root. Named tables expose import, formatting, aggregation, ranking and selection as separate steps. The validation runner executes this file through R's DBI/DuckDB connection; none of the SQL input tables are supplied by R.

`excel/queries/` contains one Power Query M source per named reference. Create a text parameter named `SourceFolder` pointing to the checkout's `data/raw/ssa` directory. Import the annual query first, then the ranked query, then the remaining references. Keep the annual query connection-only because its 1,990,503 rows exceed a worksheet's limit. The other outputs fit on worksheets. These query sources have not yet been imported or refreshed in Excel; the workbook and native verification remain outstanding.

The Power Query steps correspond to [folder import](https://learn.microsoft.com/en-us/power-query/connectors/folder), [grouping](https://learn.microsoft.com/en-us/powerquery-m/table-group), merging and [indexing](https://learn.microsoft.com/en-us/powerquery-m/table-addindexcolumn). Within-decade ranking requires an index inside each group. The sorted nested tables make that reset explicit. Alphabetical ties must be checked against R after native refresh; do not assume the host's text collation is equivalent.

## Reproduce baby-name parity checks
Use an output directory outside the repository for the exported verification data:

```sh
Rscript translations/validation/export_baby_reference.R /tmp/barkonomics-baby-parity
python translations/validation/check_baby_names.py /tmp/barkonomics-baby-parity
```

The R runner executes the actual preparation chunks in `baby-names.qmd`, excluding charts, and independently runs the SQL source. Python then executes its own preparation and compares both translations with R. Every output row and column is checked after sorting, including duplicate annual rows and all tied decades. Integer and text values must match exactly. Weighted average years use an absolute tolerance of 0.000000001 year. Storage-type differences are permitted where their values agree.

On December 2, Python and DuckDB passed all seven comparisons: 1,990,503 annual rows; 328,552 ranked name/decade rows; 1,400 top-100 pairs; 99,538 distinct names; 103,069 peak-count pairs; 99,595 highest-rank pairs; and 99,538 weighted averages. This does not verify Excel or the later dog/income stages.
