# Shared analysis review
This is a review checkpoint for the R workflow and its interpretation, not a completed four-framework submission.

## Files and contribution boundaries
- [Draft analysis PR #13](https://github.com/Barkonomics-DataWrangling/barkonomics-pet-names/pull/13) contains the combined review work on `aslan/shared-final-analysis`.
- [Aslan's preparation PR #11](https://github.com/Barkonomics-DataWrangling/barkonomics-pet-names/pull/11) and [Shweta's preparation PR #9](https://github.com/Barkonomics-DataWrangling/barkonomics-pet-names/pull/9) remain separate. The analysis PR currently depends on Aslan's preparation branch; it must not be merged into that preparation branch.
- [final-analysis.qmd](../final-analysis.qmd) includes dog–baby preparation once and the proposed income preparation once. Its intermediate tables stay in memory.
- The finished inputs are `dogs_with_baby_name_measures` (one estimated dog per row) and `zip_income` (one postal ZIP per row). The ZIP left join attaches ZCTA, geographic classification, income status and fixed income band to each dog. The proposed income implementation remains for joint review.

## Review the preparation handoff
Please check the proposed [income preparation](../income-areas.qmd), particularly the ZIP-to-ZCTA mapping, NYC classification, special income values and four fixed bands. Capped incomes stay numerically missing with their "$250,000 or more" status, and enter the highest band. The existing question about the source and wording of the income-reliability categories remains open; those categories do not exclude records.

The coverage report retains the explanation and examples of all 481 exclusions. It selects 96,329 dogs, including 379 with capped incomes. Our name-history comparisons describe 77,360 recognized dogs; the initial top-100 and recognition charts use all selected dogs as their denominators.

## Read the comparisons
Start with the top-100 decade chart: higher-income bands have more matches to the earlier lists, while the lines are closer together for later decades. The recognition chart shows the overall difference in SSA-name coverage. The average-name-year chart summarizes historical association with an approximately 7.1-year difference between the lowest and highest bands, with considerable overlap.

The scatterplot shows individual areas. Its fitted line counts dogs equally through recognized-dog weights and describes a −2.76 name-year difference per $50,000 of area income. Capped areas appear separately. No confidence ribbon or p-value is reported. Peak-count and highest-rank comparisons show how the chosen historical measure changes the profile; the LOLA example illustrates the information lost when choosing only a maximum.

Please review whether the geographic and income descriptions are accurate, whether the charts and denominators are understandable, and whether the findings say what the displayed results support. The current comparisons are sufficient for this review; additional comparisons are not a prerequisite.

## Complete the assignment across four frameworks
The [course template](https://howisonlab.github.io/datawrangling/current/project_examples/final_project_template.html) organizes the workflow by operation, with a shared explanation followed by synchronized R tidyverse, Python pandas, DuckDB SQL and Excel Power Query tabs. Each tab shows the implementation and data after that operation. Steps may be combined differently where a framework requires it, with that difference explained.

| Workflow stage | Common behavior to preserve across implementations |
| --- | --- |
| Read and clean dog licenses | Saved input, missing-name rules, approximate age cutoff, name formatting and source-row correspondence. |
| Consolidate licenses | Agreed revision and renewal rules, same-ZIP priority, unresolved competing links, earliest retained record. This is the most involved translation and needs an explicit walkthrough in each framework. |
| Prepare baby-name references | Same 1880–2019 files, formatting, decade totals, ranking and tie treatment, historical name measures. |
| Match dog and baby names | Retain each dog once in the handoff, preserve all matching decades and distinguish unrecognized names. Flat dog–decade relations may represent list columns in SQL and Excel. |
| Prepare income | Same crosswalk and Census inputs, special-value handling, NYC classification and fixed income bands. |
| Join and select the comparison population | Same ZIP key, coverage categories, capped-income treatment and exclusions. |
| Calculate comparison outputs | Same denominators, equal-dog weighting, historical summaries and regression input population. |

For each stage, compare row counts and meaningful values across frameworks, with concrete examples. SQL and Excel must implement the transformations rather than start from R's finished tables. Agree how the final charts and model calculation are demonstrated in each framework as part of the implementation plan. Do not require identical internal table layouts when the outputs have the same meaning.

The remaining deliverable work includes the four-framework implementations, step-level tabs and course setup, readable input screenshots, Excel steps/screenshots, shared challenge and learning sections, and a complete render of the self-contained HTML. The current R-only render is a review artifact. Schedule the implementation work together rather than treating an R analysis checkpoint as assignment completion.
