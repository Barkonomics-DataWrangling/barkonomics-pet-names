# Translation review
The translations preserve the current R rules. They do not establish collaborator acceptance of the dog consolidation or the proposed income preparation.

## What needs a walkthrough
- **SQL license grouping:** a recursive query repeatedly joins the accepted assignments to carry a group number along a chain. It makes no new matching decisions. This extends beyond introductory joins and aggregation.
- **Python ranking:** sorting by births descending and name ascending, then `groupby(...).cumcount() + 1`, reproduces the R sequential ranking, including alphabetical tie-breaking.
- **Excel ranking:** Group By creates a table for each decade; sorting and indexing happen inside each table. A single index across the entire dataset would be incorrect.
- **Excel license grouping:** `List.Generate` repeats the table lookup/update steps. This is an M-language extension, not a sequence that can be reproduced entirely by standard menu clicks.
- **List expansion:** pandas keeps a missing placeholder when exploding an absent decade list. The translation removes that placeholder after expansion, while keeping the dog in the previously calculated denominator.
- **Weighted regression:** Python uses weighted least squares on area averages with recognized-dog counts as weights. SQL computes the equivalent individual-dog slope. Excel expresses the weighted slope through weighted means, cross-products and squared deviations. Capped-income areas remain outside the numeric fit and inside the band comparisons.

## Verification and remaining review
- Workbook source combination is enabled with explicit approval. All 41,061 native ZIP-income rows and ten columns match R.
- Native Excel has saved all 96,810 prepared dogs, with every output field independently verified against R. All 100,105 source-license memberships also match R exactly. All seven baby-reference counts are saved and match. All 99,538 weighted average years match R within 1e-9 year. All seven baby-reference contents pass full-row comparison, including the 1,990,503 annual records. All 17 matching/income/analysis tables and the regression slope pass full-row native Excel comparison with R. Combined queries use verified native preparation outputs; R references are read only by the external checker.
- The assembled HTML and all four standalone preparation/matching notebooks execute successfully. The assembled framework tabs passed a browser spot check. Explanatory charts can use the verified R summary data; their drawing code need not be duplicated in every framework.
- The workbook preserves complete results in compressed verification sheets. Sequential refresh of preparation before the combined check is documented; the editable Top-100 comparison chart, income-year summary and Read me sheet provide the reading interface. The report embeds 26 saved Excel previews and a native chart screenshot. Fresh-machine source paths still need updating before refresh.
- Confirm how much of the advanced grouping machinery to explain live during the interview. The implementation preserves the agreed rules; simplifying the research rules is a separate decision.

## Existing collaboration decisions
Shweta's review of the income handoff, interpretation and remaining work ownership is still open. Translation work is isolated in PR #15 and can proceed without merging either preparation branch. No new income thresholds, name definitions or analyses are introduced here.
