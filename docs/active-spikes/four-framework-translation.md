---
attention: live
reviewed: 2026-12-02
tags: [barkonomics, translation, sql, python, excel]
---
# Translate the settled R workflow
[Issue #14](https://github.com/Barkonomics-DataWrangling/barkonomics-pet-names/issues/14) owns translation. The branch is `aslan/four-framework-translation`, based on `aslan/shared-final-analysis` after its tracking cleanup. The draft PR targets that analysis branch so reviewers see only translation work. After prerequisite integration, retarget to main and inspect the diff; do not merge into the preparation branches.

Continues from: docs/active-spikes/shared-final-analysis.md

## Scope and current boundary
Aslan authorized proceeding against the current R implementation without waiting for a collaborator meeting. Shweta's income and shared-analysis review remains open; this does not record her agreement or assign her work. The first checkpoint is this baby-name plan, presented before adding implementation code. Later checkpoints cover dog consolidation, matching, income preparation, comparisons and four-framework report assembly.

The R rules and their explanations are the working baseline. Translate the operations and their meaning, not every R syntax choice. Read the original saved sources in each framework. Keep named intermediate stages and purposeful previews; avoid concealing the transformations behind general-purpose wrappers. When a course example does not cover a needed operation, identify and explain that small extension.

## Baby-name outputs to preserve
All seven references already exist in `baby-names.qmd`:
- `baby_names_yearly_prepared`: published name/sex/year records, formatted name and decade. The filename is retained during import and dropped after extracting year.
- `baby_names_rank_by_decade_prepared`: one formatted name per decade, summed births and its sequential rank.
- `baby_names_top100_by_decade_prepared`: name/decade pairs at ranks 1–100; 100 per decade, 1,400 in total.
- `all_distinct_baby_names`: one row per formatted name anywhere in the selected records, including names outside the top 100.
- `baby_names_peak_birth_count_decade`: all decades tied for each name's largest birth count, with the peak count.
- `baby_names_best_rank_decade`: all decades tied for each name's smallest numerical rank. The report calls these highest-ranked decades.
- `baby_names_average_birth_year`: one birth-count-weighted average year per name, keeping fractional values.

Use the same 140 annual files, 1880–2019. Do not accidentally include the saved partial 2020s. Retain both sex categories in annual records and combine them when calculating name-level and decade summaries. Normalize full names with uppercase and removal of whitespace/hyphens; do not shorten names or add nickname matching.

## Step 1: read the annual files and retain their year
**SQL:** DuckDB reads the saved headerless CSV-formatted text files with explicit column names and types. Keep its source filename field, derive year, and restrict the input to the selected period. Put import, year extraction/type conversion and decade calculation in separately named stages. Direct DuckDB multi-file import is a documented implementation detail, not a claim that this exact import appears in the course lesson.

**Python:** follow the course FAQ's visible file loop: read one file with `pd.read_csv`, attach the source filename, append its dataframe to a collection, and concatenate after the loop. Show a single-file preview first. Use explicit header/names settings and preserve literal names rather than pandas' default interpretation of strings such as NA. Extract year and convert its type in separate steps, then calculate decade.

**Excel:** use Power Query's folder/combine workflow with a headerless sample-file transform. Retain the filename, extract the year, filter to 1880–2019 and add decade. Verify the available folder/import route in the installed Mac Excel version before documenting exact clicks. The annual data exceed the worksheet row limit, so keep the raw/annual queries as connections and load compact reference outputs to sheets. Do not truncate or substitute R-prepared data.

## Step 2: format names and total births by decade
Each framework shows original versus formatted examples, then groups by formatted name and decade and sums births across years and sex.

**SQL:** `SELECT` expressions in named stages, then `GROUP BY name, decade` and `SUM(births)`.

**Python:** short `.assign()` chains with `pd.col`, followed by `.groupby(...).agg(...)` with named outputs and `.reset_index()`, matching the course's preferred dataframe style.

**Excel:** uppercase and replacement/custom-column steps, then Group By with a Sum operation. Confirm whitespace removal matches R rather than assuming Trim removes internal whitespace.

## Step 3: rank within each decade and retain the top 100
Sort by births descending and name ascending within each decade. Number rows from one; filter rank at 100 in a subsequent step. Alphabetical order breaks equal birth-count ties, so each decade has exactly 100 selected names.

**SQL:** the course demonstrates `ROW_NUMBER() OVER (PARTITION BY ... ORDER BY ...)`. Use decade as the partition and births descending/name ascending as the order. A named stage makes the rank available to the next filtering query.

**Python:** sort explicitly, then number rows within each decade using `groupby(...).cumcount() + 1`. This is a small extension beyond the introductory pandas pages inspected; explain it as the counterpart of R's `row_number()`, show its result, and do not hide it in a custom function.

**Excel:** group by decade with All Rows, explicitly sort each nested table by births and name, add a one-based index inside each group, and expand. Per-group indexing needs a short, explained M step; standard global indexing would not restart for each decade. Do not rely on Group By preserving an earlier sort.

## Step 4: select peak-count and highest-ranked decades
For peak count, first make a name/maximum-birth-count lookup, then join it back on name and birth count. For highest rank, make a name/minimum-rank lookup and join it back on name and rank. Use the complete ranked reference, not only the top 100.

**SQL:** `GROUP BY` with `MAX` or `MIN`, followed by a join to the full name–decade table.

**Python:** `.groupby().agg().reset_index()` followed by `.merge()` on the two identifying columns.

**Excel:** Group By with Max/Min, then Merge Queries on name plus the selected value and expand the matching decades.

This uses the taught aggregation/lookup vocabulary and retains every tied decade. A two-row example with equal maxima should stay two rows after the join. It does not change the alphabetical tie-breaking used earlier to rank different names within a decade.

## Step 5: calculate weighted average birth year and distinct names
Use three visible operations: calculate year × births; group by name and sum that product and births; divide the two totals. Use sufficiently wide numeric types for the products and sums, and non-integer division for the final average. Do not average decade labels or take an unweighted mean of annual records.

SQL uses calculated columns, `SUM` and division; Python uses `.assign`, named `.agg` and a final `.assign`; Excel uses Custom Column, Group By and a final division column. A separate distinct-name output comes from the full prepared annual reference: SQL `DISTINCT`, pandas `drop_duplicates`, or Power Query Remove Duplicates after selecting name.

## Validation and report layout
First compare each framework to R at the annual, decade and reference handoffs. Check selected files/years, row multiplicities, formatted names, birth totals, name/decade keys, ranks and all tied selections exactly. Compare average years by name using a documented small floating-point tolerance. Sorting for comparison is separate from changing analytical rank order.

Use ALICE and OLIVER for familiar previews, plus a real tied name selected from the reference. Retain a small hand-entered tie example if it explains the mechanics better. Counts alone cannot establish equivalent rows.

Organize the report by these operations with synchronized R/Python/SQL/Excel tabs, as the course template specifies. Keep the existing R calculations working. Python and SQL can use separate namespaces/connections to avoid replacing R objects; Excel should supply a refreshable workbook with named queries and documented Applied Steps. Real Excel refresh/readback is required before claiming equivalence. Presentation charts can share the verified summary data; copying R's explanatory drawing code into every language is not a preparation requirement.

## Course sources and necessary extensions
- [Pandas transforms](https://howisonlab.github.io/datawrangling/current/python_pandas/python_pandas_intro.html): chaining, query, assign with pd.col, string operations and merge.
- [Pandas aggregation](https://howisonlab.github.io/datawrangling/current/python_pandas/pandas_wider_aggregation.html): named groupby/agg and reset_index.
- [SQL grouping and ranking](https://howisonlab.github.io/datawrangling/current/sql_transforms/sql_group_aggregate.html): aggregates, named query stages and partitioned row numbering.
- [Power Query](https://howisonlab.github.io/datawrangling/current/excel/power_query/power_query.html): visible transformation steps, custom columns, grouping and merging.
- [Course FAQ](https://howisonlab.github.io/datawrangling/current/faq_transforms.html#get-data-from-filenames): filename-derived fields and multi-file reading in Python and Power Query.
- [Report template](https://howisonlab.github.io/datawrangling/current/project_examples/final_project_template.html): shared step explanations and synchronized framework tabs.
- [DuckDB multiple-file reading](https://duckdb.org/docs/stable/data/multiple_files/overview): direct source import.
- [Excel Power Query limits](https://support.microsoft.com/en-us/excel/power-query-specifications-and-limits-in-excel): worksheet output is limited to 1,048,576 rows. Keep the approximately two million annual source records in a connection/query, not a worksheet.

The import details, pandas per-group counter and Power Query per-group index are the main extensions to explain. Python and DuckDB preparation, matching, income and comparison outputs pass row-level parity checks against R under the course pandas 3 environment. Power Query annual-source import has refreshed in native Excel; derived outputs and full equivalence remain under verification. The assembled report executes all 661 chunks successfully; its 88 framework tabsets render and switch correctly.

## Questions and verification gaps for the implementation review
- Excel: establish a refreshable workbook and verify all query outputs natively; inspect alphabetical collation for tied birth counts. Keep the annual table connection-only.
- Report environment: pandas 3.1.2 parity passed. The assembled framework tabs execute and render; reuse the official installed DuckDB extensions when the course connection creates a temporary home.
- Collaborator feedback may amend the R consolidation baseline; translations must track any explicitly accepted changes rather than treat current implementation as joint approval.

## Dog grouping translation
Python repeats the same table lookups as R. SQL uses a recursive CTE that starts at licenses without an incoming assignment and repeatedly joins the accepted assignment table to carry the root group forward. This preserves the R group labels and every source membership in the current snapshot. It is a necessary SQL extension to explain, not a claim that recursive queries appeared in the introductory lessons. The Power Query implementation is written. Native Excel verification remains in progress; the combined income query encounters a source-combination restriction while both input imports work separately.
