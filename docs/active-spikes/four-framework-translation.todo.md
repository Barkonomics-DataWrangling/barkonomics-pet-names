---
attention: live
reviewed: 2026-12-02
tags: [barkonomics, translation]
---
# Four-framework translation tasks
[Issue #14](https://github.com/Barkonomics-DataWrangling/barkonomics-pet-names/issues/14) · [plan](four-framework-translation.md)
## Current checkpoint
Baby-name Python and DuckDB implementations pass full output parity against R. Power Query sources are written; Excel import/refresh and report tabs remain outstanding. R remains unchanged. The branch `aslan/four-framework-translation` depends on `aslan/shared-final-analysis`; its draft PR isolates translation work. Aslan authorized forward implementation against the R baseline, with the baby-name plan presented before code. Collaborator review remains open.
## To do
- Inspect the installed Excel/Power Query import and refresh capabilities; confirm a workable raw-data connection before building the workbook.
- Implement baby-name import, formatting, decade counts/ranks and all seven references in Python pandas, DuckDB SQL and Excel Power Query using small explained stages.
- Verify annual records, totals, ranks, top-100 membership, all peak/rank ties and weighted means against R; include ALICE/OLIVER and tie previews.
- Add populated framework tabs beside the corresponding R steps and verify a fresh report execution.
- Translate dog preparation and consolidation, including source correspondence and earliest observed record selection; keep rule decisions unchanged.
- Translate dog–baby matching, income preparation, the ZIP join and coverage selection.
- Translate the agreed comparison summaries with identical denominators, weights and capped-income treatment.
- Refresh and inspect the actual Excel workbook; render and inspect the final four-framework report.
- Incorporate explicit collaborator feedback, then retarget the translation PR after prerequisites integrate; no merges are currently authorized.
## Done
- December 2: presented the baby-name plan before code. Implemented independent raw-source Python and DuckDB preparation; executed the actual R notebook preparation chunks as the reference. All seven outputs match row for row (1,990,503 annual rows through 99,538 weighted averages); average tolerance is 1e-9 year. Added repeatable verification runners.
- December 2: wrote seven Power Query source files with explicit grouping, sorting, indexing and tie-preserving joins. These have not run in native Excel; no workbook equivalence is claimed.
- December 1: created issue #14 after checking the preparation and shared-analysis tracking. Verified PR #13's published R checkpoint and created a separate branch/worktree after the tracking cleanup.
- December 1: inspected the current baby-name notebook and the course's pandas, SQL grouping/ranking, Power Query, FAQ and report-template examples. Prepared an operation-by-operation plan with explicit tie semantics and the Excel worksheet-size constraint. No implementation code added.
