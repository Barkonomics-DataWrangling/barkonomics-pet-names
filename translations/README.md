# Framework translations
Run commands from the repository root. The R notebooks remain the reference implementation. Translation work is isolated in PR #15; this directory does not record collaborator acceptance of the shared analysis.

## Baby-name preparation
`python/baby_names.py` reads the saved annual files and leaves named intermediate and output dataframes available for inspection. It uses pandas; it does not import R-prepared tables. Run it with `python translations/python/baby_names.py`, or execute its sections in a Python notebook. The complete workflow and assembled report have been verified with pandas 3.1.2.

`sql/baby_names.sql` reads the saved files directly in DuckDB. Execute the statements in order from the repository root. Named tables expose import, formatting, aggregation, ranking and selection as separate steps. The validation runner executes this file through R's DBI/DuckDB connection; none of the SQL input tables are supplied by R.

`excel/queries/` contains one Power Query M source per named reference. Create a text parameter named `SourceFolder` pointing to the checkout's `data/raw/ssa` directory. Import the annual query first, then the ranked query, then the remaining references. Keep the annual query connection-only because its 1,990,503 rows exceed a worksheet's limit. The other outputs fit on worksheets. The native workbook is `excel/Barkonomics-translations.xlsx`. Its annual-source check and all seven matching reference counts have refreshed and been saved. All seven baby-reference outputs have passed full-row comparison against R, including every annual row and tied decade.

The Power Query steps correspond to [folder import](https://learn.microsoft.com/en-us/power-query/connectors/folder), [grouping](https://learn.microsoft.com/en-us/powerquery-m/table-group), merging and [indexing](https://learn.microsoft.com/en-us/powerquery-m/table-addindexcolumn). Within-decade ranking requires an index inside each group. The sorted nested tables make that reset explicit. Alphabetical ties must be checked against R after native refresh; do not assume the host's text collation is equivalent.

## Reproduce baby-name parity checks
Use an output directory outside the repository for the exported verification data:

```sh
Rscript translations/validation/export_baby_reference.R /tmp/barkonomics-baby-parity
python translations/validation/check_baby_names.py /tmp/barkonomics-baby-parity
```

The R runner executes the actual preparation chunks in `baby-names.qmd`, excluding charts, and independently runs the SQL source. Python then executes its own preparation and compares both translations with R. Every output row and column is checked after sorting, including duplicate annual rows and all tied decades. Integer and text values must match exactly. Weighted average years use an absolute tolerance of 0.000000001 year. Storage-type differences are permitted where their values agree.

On December 2, Python and DuckDB passed all seven comparisons: 1,990,503 annual rows; 328,552 ranked name/decade rows; 1,400 top-100 pairs; 99,538 distinct names; 103,069 peak-count pairs; 99,595 highest-rank pairs; and 99,538 weighted averages. This does not verify Excel or the later dog/income stages.

## Dog preparation
`python/dog_names.py` and `sql/dog_names.sql` independently read the saved dog CSV. They apply the same missing-name and age exclusions, formatting, exact-copy removal, term-revision priority, same-ZIP competition checks, cross-ZIP competition checks, grouping and earliest-record selection as R.

Python repeats visible merge/update steps until group numbers stop changing. SQL uses a recursive query: start with licenses that receive no assignment, then repeatedly join their assigned successors to pass along the root group number. This is an extension beyond the introductory SQL operations and needs explanation in the report. Neither operation decides which links qualify; matching decisions are complete before grouping.

```sh
Rscript translations/validation/export_dog_reference.R /tmp/barkonomics-dog-parity
python translations/validation/check_dog_names.py /tmp/barkonomics-dog-parity
```

On December 2, both translations matched R's 96,810 prepared dogs, all 100,105 eligible source memberships, 99,312 distinct-license group assignments, 62 accepted term revisions, 2,323 same-ZIP candidates, 141 reviewed cross-ZIP candidates, 170 cross-ZIP priority decisions and 2,440 accepted continuation links. All record/decision comparisons are exact. The missing-name summary's counts match exactly; its proportions allow 1e-15 absolute tolerance for CSV floating-point serialization. Tests compare every row, not only these counts. The native Excel dog query has refreshed and been saved. Independent workbook readback matches all 96,810 prepared dogs and every output field exactly. All 100,105 source-license memberships also match R exactly. Intermediate link-decision verification remains outstanding.

## Matching, income and analysis
Run the complete Python workflow with `python translations/python/run_workflow.py`. Install `translations/requirements.txt` in an isolated environment first. The runner only executes the visible modules in dependency order; transformations remain in those files. It requires pandas 3, openpyxl for reading the source crosswalk, and statsmodels for the weighted regression.

For SQL, execute `dog_names.sql`, `baby_names.sql`, `dog_baby_matching.sql`, `income_areas.sql` and `final_analysis.sql` in that order in one DuckDB connection. Install DuckDB's official `excel` and `json` extensions once. SQL reads the workbook and JSON directly. Blank workbook ZCTAs are explicitly converted to NULL, matching R's readxl behavior.

Both implementations collect ordered decade lists before joining to dogs. Python's `explode()` retains a missing placeholder when a list is absent, so the comparison explicitly removes that placeholder after expansion. Denominators are counted beforehand. SQL `unnest()` naturally produces no rows for a missing list. Neither path excludes unrecognized dogs from the all-dog denominator.

The Python regression uses [statsmodels' formula interface](https://www.statsmodels.org/stable/generated/statsmodels.formula.api.wls.html) with recognized-dog counts as area weights. SQL fits the equivalent line on individual recognized dogs using `regr_slope` and `regr_intercept`. Capped areas remain in income-band comparisons and their separate scatterplot data, but do not supply numeric incomes to either fit. No p-value or confidence interval is added.

```sh
Rscript translations/validation/export_analysis_reference.R /tmp/barkonomics-analysis-parity
python translations/validation/check_analysis.py /tmp/barkonomics-analysis-parity
```

This check executes the original R preparation, matching, income and selected analysis chunks, then independently executes the SQL files and Python modules. JSON preserves the decade lists for comparison. Keys, categories, counts and list contents must match exactly; calculated floating-point measures allow 1e-8 absolute error. Native Excel also passes all 17 table comparisons and the regression slope check. All 661 chunks of the assembled report execute successfully, and its 88 framework tabsets have been checked for valid rendering; a browser spot check confirmed language switching and contained code scrolling.

## Native Excel verification
For a lossless comparison without placing the two-million-row annual table on a worksheet, generate a verification-only query:

```sh
python translations/validation/build_excel_baby_export.py /tmp/barkonomics-baby-export.txt
```

Paste it into a native blank query named `baby_verification_export`, refresh, and save. It reads the original SSA source folder and exports every row of all seven reference outputs in compressed JSON pages. No R reference enters the Excel calculation. The export uses Microsoft’s [Table.Split](https://learn.microsoft.com/en-us/powerquery-m/table-split) and [Binary.Compress](https://learn.microsoft.com/en-us/powerquery-m/binary-compress), with a guard against Excel’s cell-length limit. This is verification plumbing, separate from the course walkthrough and production transformations.

```sh
python translations/validation/check_excel_baby_export.py translations/excel/Barkonomics-translations.xlsx /tmp/barkonomics-baby-parity
```

The checker requires every output and every numbered page, reconstructs all rows, verifies schemas and row multiplicities, and compares values against R. Integer/text outputs must match exactly; weighted average years allow 1e-9 year absolute error. The native export refreshed successfully; all seven outputs passed full-row comparison against R.

`validation/build_excel_baby_check.py REFERENCE_DIRECTORY OUTPUT.txt` builds a Power Query check after `export_baby_reference.R` creates its CSV references. Paste the generated query into the native editor. It independently prepares the original SSA sources, then compares exact row multiplicities for six outputs and name-keyed average years with 1e-9 tolerance. Each result must have equal actual/expected row counts and zero mismatched keys. The R CSVs are test references only; they never supply production calculations. This native comparison has been authored but has not yet run successfully.

Mac Excel may require selecting each local file in its source dialog to establish file access. Source combination is enabled for this workbook with explicit approval. The native ZIP-income query refreshed successfully; all 41,061 rows and ten columns match R.

The assembled report and standalone `dog-names.qmd`, `baby-names.qmd`, `dog-baby-matching.qmd` and `income-areas.qmd` all rendered successfully with the translation runtime. Set `RETICULATE_PYTHON` to the Python environment containing `translations/requirements.txt` when rendering. `excel/build_query.py --scope dog` and `--scope income` produce standalone query text for isolating native refresh checks.

Read the saved native workbook checks with:

```sh
python translations/validation/check_excel_workbook.py translations/excel/Barkonomics-translations.xlsx /tmp/barkonomics-dog-parity /tmp/barkonomics-baby-parity
```

The native `baby_average_year` worksheet contains all 99,538 weighted average years; each name and value matches R within 1e-9 year. The lossless export also verifies every row of the other six baby references.

The workbook is a verified calculation checkpoint. Its Read me sheet identifies verified outputs and local source-path requirements. The compressed export sheets preserve complete results for automated checking; they are not presentation worksheets. Collaborator review and final submission assembly remain separate tasks.

## Verify combined native Excel outputs
Refresh and save `dogs_prepared`, `zip_income` and `baby_verification_export` first. Then generate a query named `analysis_verification_export`:

```sh
python translations/validation/build_excel_analysis_export.py /tmp/barkonomics-analysis-export.txt
```

Paste the generated text into a native blank query, refresh and save. This executes the unchanged matching and analysis M sources against the verified native workbook preparation tables. It decodes baby references from the lossless preparation export, avoiding another source refresh. R supplies no Excel input. This is a staged composition check, not a claim that a single Refresh All schedules these worksheet dependencies in order.

```sh
python translations/validation/check_excel_analysis_export.py translations/excel/Barkonomics-translations.xlsx /tmp/barkonomics-analysis-parity
```

All 17 tables pass: 96,810 matched dogs and income-joined dogs; 41,061 ZIP lookup rows; 96,329 selected dogs; coverage and exclusion totals; recognition, decade and tie summaries; weighted name-year means and quartiles; 760 peak contributors; 180 area summaries, including three capped areas; and 177 fitted values. Keys, categories, counts and ordered decade lists match exactly. Calculated floating-point values and the slope allow 1e-8 absolute error. An absent M list and R's empty list both represent no decade matches. The slope is −2.758029243904 years per $50,000, matching the R fit.

The checker reads all exported pages, rejects missing/duplicate pages and mismatched schemas, and compares full rows rather than samples. The workbook preserves all 1,344 analysis export pages alongside the 2,726 baby-reference pages. To display an analysis output directly in Excel, use `python translations/excel/build_query.py OUTPUT.txt --scope all --result OUTPUT_NAME` and load that named result; the compressed sheets are verification artifacts.


## Read the saved Excel summary
The `income_year_summary` worksheet displays the four income bands with recognized-dog counts, mean baby birth years and quartiles. Its `review_average_years.pq` query decodes the saved native analysis result; it does not recalculate the analysis or import R results. Refresh `analysis_verification_export` first, then this view when inputs change. All four rows and five fields were checked against the R reference. The other compressed exports remain verification storage, not walkthrough tables.

## Reading the Excel results
The workbook's **Read me** sheet directs readers to **Top-100 comparison**, the editable native Excel chart; **top100_chart**, its decade-by-income-band data; and **income_year_summary**, the four income-band means, quartiles and counts. The preparation sheets retain the dog records, source memberships, income lookup and baby-name averages. The two compressed verification sheets preserve complete results for automated checks; they are not the reading interface.

The chart uses the native Power Query result, reshaped by `queries/review_top100_chart.pq`. In Excel, select `top100_chart!A1:E15`, insert a scatter chart with straight lines and markers, format the vertical axis as percentages, and set decade bounds to 1880–2010 with a ten-year interval. Its denominator includes all selected dogs in each band, and one dog can match several decades.

`python translations/excel/export_previews.py` reads the saved workbook without modifying it and exports small HTML previews. Run it after native refresh, then run `python translations/report_tabs.py` before rendering the report. The previews explicitly identify themselves as saved native Excel results. They are not fresh Power Query evaluations during Quarto rendering.
