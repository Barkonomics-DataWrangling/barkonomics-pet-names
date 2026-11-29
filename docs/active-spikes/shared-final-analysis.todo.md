---
attention: live
reviewed: 2026-11-28
tags: [barkonomics, analysis]
---
# Shared final-analysis tasks
[Issue #12](https://github.com/Barkonomics-DataWrangling/barkonomics-pet-names/issues/12) · [scope and source provenance](shared-final-analysis.md)
## Current checkpoint
Review the working R analysis with Shweta through draft PR #13. Both preparation branches remain separate. Complete the other three framework implementations and step-level tabbed report before assignment submission.
## To do
- Reconcile the proposed income interface with Shweta; do not infer her acceptance.
- Review the R workflow and proposed findings with Shweta using [the review guide](../shared-analysis-review.md).
- Implement and verify the workflow in Python pandas, DuckDB SQL and Excel Power Query, then present equivalent operations in synchronized framework tabs.
- Complete input screenshots, course setup, challenge and learning sections; render and inspect the full four-framework HTML before submission.
- Retarget the draft PR to main after preparation dependencies land; verify the review diff and avoid merging the analysis into the preparation branch.
## Done
- Established a separate issue and branch from the published preparation checkpoint.
- Imported only the proposed income-preparation notebook and its two saved inputs, preserving source provenance.
- Added the ZIP left join and coverage examples directly in final-analysis.qmd; all 96,810 dogs and baby-name fields remain. The temporary execution checks unique ZIP keys, preserved rows/fields and reconciled coverage totals. Selected NYC ZIPs: 95,950 ordinary estimates, 379 capped estimates and 18 unavailable estimates; 410 dogs outside the NYC rule and 53 unmatched ZIPs.
- Recorded Aslan’s approval to retain capped incomes and exclude unavailable incomes, plus the discussion of geographic exclusions. Added a count/percentage preview without filtering rows and documented that zero-padding recovers no additional NYC matches.
- Applied the approved division of responsibilities: fixed income bands in income-areas.qmd; coverage reporting followed by NYC and income-status filtering in final-analysis.qmd. Reused the four round-dollar boundaries recorded as approved on November 9 in dog-baby-name-data.todo.md. Capped estimates enter the highest band without changing numeric income.
- Implemented the approved first comparisons in small steps: count band denominators, expand decade lists, count matches, attach denominators and calculate shares; separately summarize overall recognition. Added consistent income colors, sample-size labels, a decade line chart and a zero-based recognition bar chart.
- Verified all 56 band/decade numerators and denominators against independent name-membership calculations, all four recognition counts against the distinct SSA reference, and absence of repeated dog/decade pairs. Visually inspected both PNG previews. Recognition shares range from 78.0% to 82.3%; the earlier-decade profiles differ more than the mid-century profiles. Interpretation remains for review.
- Added the approved average-name-year comparison: explicit removal of missing name-year values for this summary only, equal-dog mean and quartiles by income band, coverage lookup, and a horizontal dot/range plot. Unrecognized dogs remain in the main comparison table and earlier all-dog denominators.
- Verified the average-year comparison includes exactly the 77,360 SSA-recognized dogs in the selected population, with one contribution per dog. Means, quartiles and counts reconcile; visually inspected the plot. Low-to-high income-band means are 1985.4, 1983.0, 1980.1 and 1978.3, with substantial overlap in the middle-50% ranges. No significance or causal claim is made.
- Implemented the approved peak-count and highest-ranked decade comparisons with recognized-dog denominators, every tied decade retained, explicit zero counts, a tie summary and adjacent panels with matching scales and colors.
- Verified all 112 band/decade counts against independent name-reference membership, matched denominators and unique dog/decade pairs; inspected the paired chart. Peak-count ties affect 281 dogs and highest-rank ties affect 538 of 77,360 recognized dogs.
- Added and executed the 1920s contributor and LOLA comparison chunks. Checked the equal-dog average-name-year income gradient under the appendix’s eight alternative consolidation rule sets; results retained in temporary review output, not added to the main report.
- Added the approved descriptive ZCTA scatterplot: equal-dog means, point area proportional to recognized-dog counts, and a separate capped-income panel with shared year and size scales. The 177 numeric-income areas cover 77,049 recognized dogs; three capped areas cover 311. Checked that count-weighted area means reproduce every existing band mean.
- Added the approved weighted regression line without a confidence ribbon or p-value. Fit covers 77,049 recognized dogs in 177 numeric-income areas; capped areas remain separately visible. Verified its coefficients match an equal-weight individual-dog fit: slope −2.758 name-years per $50,000. Inspected the updated chart.
- Completed the R-review editorial pass with the decade chart leading the findings and explicit comparison coverage. Rendered final-analysis.html successfully in a fresh R session (293 stages); confirmed all 25 figures and script/style resources are embedded. Added the collaborator review guide and tracked the remaining four-framework work.
