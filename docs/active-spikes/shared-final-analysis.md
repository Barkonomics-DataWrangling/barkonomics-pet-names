---
attention: live
reviewed: 2026-12-01
tags: [barkonomics, analysis, reconciliation]
---
# Connect preparation and develop the shared analysis
[Issue #12](https://github.com/Barkonomics-DataWrangling/barkonomics-pet-names/issues/12) owns this shared outcome. This branch begins at Aslan’s preparation checkpoint `765ebe6` from PR #11. Its draft PR targets `aslan/dog-baby-name-data` temporarily to isolate the additional work; do not merge it into that preparation branch. Retarget to main after the preparation dependency is integrated, then inspect the diff again.

Continues from: docs/active-spikes/dog-baby-name-data.md

Continues in: docs/active-spikes/four-framework-translation.md

## Inputs and provenance
Aslan’s `dogs_with_baby_name_measures` has one row per estimated dog and preserves the selected source license, ZIP and baby-name measures. `dog-baby-matching.qmd` owns its preparation.

The proposed `zip_income` interface has one row per postal ZIP with the mapped ZCTA, borough classification, income, margin of error, status and relative-uncertainty fields. Its `income-areas.qmd` was initially imported from suggestion commit [9805346](https://github.com/Barkonomics-DataWrangling/barkonomics-pet-names/commit/9805346ef59149711251018944a8e9d8adca6561), authored by Aslan, based on Shweta’s income preparation in [64cd25c](https://github.com/Barkonomics-DataWrangling/barkonomics-pet-names/commit/64cd25c37d058a144a34fe23166bccfc995947f8). The two saved source files are copied byte for byte from [b13c1d7](https://github.com/Barkonomics-DataWrangling/barkonomics-pet-names/commit/b13c1d7a8d8f24209f109bc12ddfb5bfc3451dfd). Original commits and both contribution branches remain intact. This scoped import does not bring in Shweta’s final report, old analysis consumers, slide documents or older workflow configuration.

This is a proposed integration, not a statement that Shweta accepted the income suggestions. Her PR #9 remains the record of her submitted contribution; issue #2 owns that preparation.

## Initial boundary
The final report includes dog–baby matching once and income preparation once, then joins the two by recorded ZIP. All intermediate tables stay in memory. The join retains every dog, keeps ZIP unchanged and reports coverage before exclusions. Income preparation assigns the four approved fixed-dollar bands; the final report applies NYC and income-availability exclusions after reporting coverage. The first comparisons calculate top-100 decade matches and overall SSA recognition by income band, with every selected dog counted equally. The additional historical measures and weighted scatterplot are implemented; the proposed interpretation is ready for collaborator review.

## Comparison population
For the income-band comparison, retain NYC-selected ordinary and capped estimates; report outside-NYC, unmatched-ZIP and unavailable-income exclusions. Keep capped numeric incomes missing and preserve their status. The preview reports counts and percentages of all prepared dogs before filtering a separate comparison table. The fixed bands are under $50,000, $50,000–under $100,000, $100,000–under $150,000 and $150,000 or more, as recorded in the November 9 preparation decisions. The selected first charts are decade-match shares and overall SSA recognition, both using all selected dogs in each band as the denominator. The final interpretation concerns the observed neighborhood-income and name-history association.

The income notebook retains its open decision about the source and wording of the relative-uncertainty categories. That does not affect the coverage counts or cause filtering.

## First comparison definitions
For each income band and each of the 14 baby-name decades, count dogs whose names appear in that decade’s top 100 and divide by all selected dogs in the band. List expansion is temporary; a dog may match several decades but counts once per decade. The four-line chart describes historical baby-name associations, not a dog time series. A separate four-bar chart reports overall SSA recognition with the same denominator and colors. Include band sample sizes in the labels. Area income describes neighborhoods rather than measured owner incomes.

## Average name-year comparison
Among selected dogs with a baby-name average year, calculate the mean of that value per income band, counting each dog equally. The source name measure already weights years by baby births; do not apply a second birth-count weighting across dogs. Plot the band mean as a dot and the 25th–75th percentile range of dog-level name years as a line. This range describes variation, not a confidence interval. Show included dog counts and recognition coverage because this comparison omits names without a historical reference value.

## Peak-count and highest-ranked decade comparisons
Use SSA-recognized dogs as the denominator in each income band. Expand each measure's decade list separately and count every tied decade, once per dog per decade. Report dogs with ties by measure and income band. Two adjacent line panels share income colors and vertical scales; percentages summed across decades can exceed 100%. Peak count describes the largest published number of births bearing a name; highest rank describes its strongest position against other names.

## Presentation and remaining review
Lead the interpretation with the top-100 decade profiles and overall recognition chart. Use the average name-year comparison and area scatterplot as supporting summaries. Use peak-count and highest-ranked decades to demonstrate dependence on the definition of historical popularity. The notebook includes a 1920s contributor table and LOLA's near-peak decades. The approved descriptive regression uses numeric-income ZCTAs, recognized-dog counts as weights, and income in $50,000 increments. Show its fitted line and slope without a confidence ribbon or p-value; capped areas stay in their separate panel. Correlation tests and inferential claims are not included. Shweta's included name-patterns.qmd uses an unweighted area-level Pearson correlation of log income with mean name year for names with at least 100 published births, plus a fitted linear trend. The separate analysis-extensions.qmd has weighted models but is not included by her final-analysis.qmd.

## November 30 HTML review
Aslan approved source examples, the template setup, separation of compound-name and unknown-breed reporting, explicit procedure-column labels, readable HTML tables and modest styling. The joint challenge is a draft for both collaborators; Aslan’s learning account emphasizes judgment, deterministic boundaries and tools used to understand the implementation. The approved semantic hierarchy is implemented, retaining detailed instructional headings and grouping income preparation with the income join. Missing framework implementations remain tracked in the task file rather than visible TODOs or empty tabs.

## Heading and publication ownership
Aslan approved the semantic hierarchy on November 30: retain the dog/baby parent, group income preparation and the dog-income join together, and preserve the detailed instructional headings below them. The final report lists Shweta before Aslan. Preparation presentation changes were published through PR #11 as 40080d8 and brought into dependent PR #13 through merge 19cf9c5. Report composition, course setup, source excerpts and report CSS are published in PR #13 through f0e7d37. Existing uncommitted preparation-checkout edits must be preserved. Optional website-inspired visual styling would use a separate proposal branch; no such branch or design has been adopted.
