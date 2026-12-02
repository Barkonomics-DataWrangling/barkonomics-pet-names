---
attention: live
reviewed: 2026-12-02
tags: [barkonomics, translation]
---
# Four-framework translation tasks
[Issue #14](https://github.com/Barkonomics-DataWrangling/barkonomics-pet-names/issues/14) · [plan](four-framework-translation.md)
## Current checkpoint
Python/DuckDB preparation, matching, income and analysis pass row-level parity against R. Native Mac Excel saved all 96,810 prepared dogs, with every output field verified against R, and all 100,105 source memberships, plus all seven matching baby-reference counts. All 99,538 weighted average years also match R within 1e-9 year. Other baby-reference contents and the remaining combined outputs remain unverified. Framework tabs are populated across preparation, matching, income and analysis; all 661 assembled chunks execute, and the 88 tabsets render correctly with synchronized language switching. R remains unchanged. The branch `aslan/four-framework-translation` depends on `aslan/shared-final-analysis`; its draft PR isolates translation work. Aslan authorized forward implementation against the R baseline, with the baby-name plan presented before code. Collaborator review remains open.
## To do
- Resolve native Excel's source-combination restriction. The project privacy option is off; permission to enable it has been requested. Both income source imports work independently.
- Complete native Excel baby-name import/refresh using the written Power Query sources. Python and SQL implementations are verified.
- Verify annual records, totals, ranks, top-100 membership, all peak/rank ties and weighted means against R; include ALICE/OLIVER and tie previews.
- Inspect intermediate Excel link decisions if final-output or membership checks expose a discrepancy; final dog fields and source correspondence now match R exactly.
- Refresh and verify the written Excel matching, income, ZIP join and coverage queries.
- Verify the written Excel comparison summaries, including denominators, weights and capped-income treatment.
- Refresh and inspect the actual Excel workbook; render and inspect the final four-framework report.
- Incorporate explicit collaborator feedback, then retarget the translation PR after prerequisites integrate; no merges are currently authorized.
## Done
- December 2: the native average-year query completed and saved all 99,538 rows. Independent readback compares every name exactly and every weighted average within 1e-9 year; existing dog and membership checks still pass.
- December 2: native Excel loaded and saved all 100,105 source-license memberships. Independent workbook readback matches every group assignment against R exactly; the 96,810 prepared-dog check still passes. Updated the repeatable checker and workbook notes.
- December 2: saved and independently read back the native workbook. All 96,810 prepared dogs and every field match R exactly; all seven baby-reference counts match. Added a repeatable workbook checker and a Read me sheet. Native income refresh explicitly reported incompatible source privacy levels; its setting remains unchanged pending approval.
- December 2: all four standalone preparation/matching notebooks rendered successfully with executable Python/SQL tabs. Published checkpoint `9a1efe3` to PR #15 and updated its description and issue #14 with verified results and remaining Excel checks. Native dog-only evaluation is running independently of the pending multi-source permission.
- December 2: the full report rendered successfully with 661 executed chunks and 88 framework tabsets, without fenced-div warnings. Browser spot check confirmed synchronized tabs and contained code scrolling. Excel query editor calculated all seven baby-reference counts correctly; worksheet loading is still running.
- December 2: saved `translations/excel/Barkonomics-translations.xlsx` through native Excel with an embedded, successfully refreshed annual-source query. Read the saved worksheet back independently: 1,990,503 records. The seven-reference query is being evaluated separately from dog and income work to isolate refresh problems.
- December 2: added operation-level framework tabs across all five workflow notebooks, generated from the independently executable Python/SQL sources and Power Query steps. A dog/baby/matching render executed all chunks; fenced-div warnings prompted a spacing correction. Full assembled rendering is being checked.
- December 2: authored the remaining Power Query queries and an embedded-query builder. Native Excel folder metadata import worked, but full refresh attempts returned gateway errors; a literal-path retry was unverified when the query window disappeared. No successful workbook refresh or Excel equivalence is claimed.
- December 2: Python (pandas 3.1.2) and SQL match all 17 checked handoff/analysis tables against R, including ordered decade lists, 41,061 ZIP lookup rows, all 96,810 dogs, the 96,329-dog comparison population, coverage, quartiles, decade shares, ties, peak contributors, 180 area summaries and fitted values. Calculated floating-point tolerance is 1e-8; all counts, categories and memberships match exactly. The slope remains −2.7580292439 years per $50,000.
- December 2: confirmed native Mac Excel Power Query supports Folder.Files through a blank query and reads the actual SSA source directory after folder access was granted. The UI does not list a Folder connector; the documented M route works.
- December 2: implemented dog preparation in Python and SQL and checked all final fields, source memberships, group assignments and link decisions against the actual R notebook chunks. Both pass: 96,810 dogs, 100,105 source memberships, 62 term revisions and 2,440 continuation links. Added repeatable verification commands.
- December 2: presented the baby-name plan before code. Implemented independent raw-source Python and DuckDB preparation; executed the actual R notebook preparation chunks as the reference. All seven outputs match row for row (1,990,503 annual rows through 99,538 weighted averages); average tolerance is 1e-9 year. Added repeatable verification runners.
- December 2: wrote seven Power Query source files with explicit grouping, sorting, indexing and tie-preserving joins. These have not run in native Excel; no workbook equivalence is claimed.
- December 1: created issue #14 after checking the preparation and shared-analysis tracking. Verified PR #13's published R checkpoint and created a separate branch/worktree after the tracking cleanup.
- December 1: inspected the current baby-name notebook and the course's pandas, SQL grouping/ranking, Power Query, FAQ and report-template examples. Prepared an operation-by-operation plan with explicit tie semantics and the Excel worksheet-size constraint. No implementation code added.
