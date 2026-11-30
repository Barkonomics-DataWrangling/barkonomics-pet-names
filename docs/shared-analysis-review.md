# Barkonomics: preparation handoff and shared analysis review
Prepared for Shweta's asynchronous review — November 29, 2026

This guide connects the implementation to the decisions we need to make together. Read the contribution map first, follow the code walkthrough, then review the findings and reply to the numbered requests. Code excerpts are from the shared-analysis checkpoint; the notebook and chunk label beside each excerpt locate the full context. Examples explicitly marked illustrative are teaching examples, not additional results.

[Shared analysis PR #13](https://github.com/Barkonomics-DataWrangling/barkonomics-pet-names/pull/13) · [Companion slides](https://docs.google.com/presentation/d/115Z16VDpGHgd59mYtzupbJkYIeg417HGuU-mAw1jgQ0/edit) · [First preparation review](https://docs.google.com/presentation/d/15lxUo5oVaeMiJuoH-nFm8dnaOQn9rk5w-Z-8A4Yf4Jk/edit)

## A. What is settled, and what is being requested?
| Status | What it means | Requested response |
| --- | --- | --- |
| Settled in Aslan's preparation | Dog cleaning, estimated-dog consolidation, baby-name measures and matching are his canonical contribution. | Understand the handoff; flag a concrete error or incompatibility. These are not a new blank-slate design vote. |
| Proposed for Shweta's preparation | The income suggestion branch illustrates changes Aslan supports to her canonical income/geography work. | Accept, adjust or discuss the specific income recommendations in D and R1–R3. Adoption is not assumed. |
| Shared analysis for joint review | The R comparisons are implemented and reviewed with Aslan. | Check calculations and interpretation, then record agreement or specific changes under R4–R5. |
| Remaining assignment work | Other framework implementations and final assembly are not complete. | Divide work and agree the integration sequence under R6–R7. |

### A1. Contribution history: where the work comes from
```text
Aslan preparation — PR #11 ────────────────┐
                                         │
Shweta income preparation — PR #9         ├─ Shared analysis — PR #13
    └─ Illustrative income suggestions ───┘
```
This is a contribution map, not an instruction to merge every branch. Aslan's dog and baby notebooks are authoritative for those assigned components; Shweta's branch is authoritative for her submitted income/geography work. The [suggestions branch](https://github.com/Barkonomics-DataWrangling/barkonomics-pet-names/tree/aslan/income-preparation-suggestions) preserves a reviewable alternative. The analysis branch uses Aslan's preparation checkpoint plus the reviewed income candidate and saved inputs, with provenance retained; it does not adopt Shweta's entire report or her overlapping dog/baby preparation.

The preparation PRs stay separate. PR #13 temporarily targets Aslan's preparation branch to isolate its diff. It must not be merged into that preparation branch. After the preparation prerequisites land in main, retarget #13 to main and inspect the resulting diff before integration. Acceptance of a review recommendation does not itself perform a merge.

### A2. Execution: what runs, and what meets in memory
```text
final-analysis.qmd
├── dog-baby-matching.qmd
│   ├── dog-names.qmd   → dogs_prepared
│   └── baby-names.qmd  → name reference tables
│   └── output: dogs_with_baby_name_measures
└── income-areas.qmd    → zip_income
    Both outputs meet by zipcode in final-analysis.qmd
```
These are notebook includes, not Git branch merges. Each preparation is included once in the assembled report. Do not also include dog-names.qmd or baby-names.qmd directly in final-analysis.qmd. The component notebooks can be run individually; the final document runs their preparation and analysis together. Intermediate tables remain in memory. The submission-facing HTML is the assembled report.

## B. Aslan's dog preparation: from licenses to estimated dogs
**Status: settled in Aslan's contribution.** The source has licenses, not a verified identifier for each dog. The output is therefore explicitly estimated dogs. The notebook's record-level previews and diagrams show what each transformation does.

### B1. Clean records before comparing licenses
Read the saved CSV, number source rows before filtering, and rename fields. Count missing values and the agreed missing-name labels, report missingness overall and by ZIP, then exclude those records. Keep birth years giving an approximate age from 0 through 25 at license issue; the cutoff is a judgment call and year subtraction is approximate. No bespoke birth-year repairs are applied. Uppercase full names and remove whitespace and hyphens for matching; do not split compound names into separate dogs. Quality counts describe the preparation without adding unused flags to its finished table.

**Source:** `dog-names.qmd` → `exclude-missing-names`.

```r
licenses_renamed |>
  drop_na(name) |>
  filter(!name %in% missing_name_labels) ->
  named_licenses

named_licenses |>
  preview()
```

**Source:** `dog-names.qmd` → `exclude-unusable-birth-years`.

```r
named_licenses |>
  mutate(issue_year = year(license_issue_date)) |>
  mutate(age_at_issue = issue_year - birth_year) ->
  licenses_with_age

licenses_with_age |>
  filter(!between(age_at_issue, 0, 25)) ->
  excluded_birth_year_licenses

excluded_birth_year_licenses |>
  count(birth_year, age_at_issue, name = "source_license_records", sort = TRUE) ->
  birth_year_exclusion_counts

birth_year_exclusion_counts

licenses_with_age |>
  filter(between(age_at_issue, 0, 25)) |>
  select(-issue_year, -age_at_issue) ->
  usable_licenses

usable_licenses |>
  preview()
```

### B2. Candidate pairs are not yet accepted connections
First collapse exact repeated prepared records. A and B then refer to two roles for the same table of licenses; each role retains both an issue date and an expiry date. Join on name, sex, birth year and breed. ZIP remains available as evidence but is not required in candidate construction.

**Source:** `dog-names.qmd` → `prepare-license-pair-columns`.

```r
licenses_unique |>
  select(name, sex, birth_year, breed,
         source_row_id, zipcode,
         license_issue_date, license_expiry_date) ->
  license_records_a

license_records_b <- license_records_a
```

**Source:** `dog-names.qmd` → `pair-matching-licenses`.

```r
license_records_a |>
  inner_join(
    license_records_b,
    by = c("name", "sex", "birth_year", "breed"),
    suffix = c("_a", "_b"),
    relationship = "many-to-many"
  ) ->
  license_pairs
```

**Source:** `dog-names.qmd` → `order-license-pairs`.

```r
license_pairs |>
  filter(license_issue_date_b > license_issue_date_a) ->
  license_pairs_in_date_order
```

**Illustrative two-record example:** records 101 and 205 share the four identifying fields; 205 has the later issue date. The join creates (101,101), (101,205), (205,101), (205,205). The date condition keeps only (101,205). It removes self-comparisons, reverse copies and same-day pairs. It does not establish that 101 and 205 belong to one dog.

### B3. Decide connections in separate stages
| Stage | Rule | Visible consequence |
| --- | --- | --- |
| Likely term revision | Same identifying fields and ZIP; issues within 14 days; same expiry month/day; later expiry year; unambiguous in both directions. | Use the replacement when comparing renewals, retaining correspondence to the replaced record. |
| Same-ZIP continuation | Renewal within 30 days before/after prior expiry with later expiry; or a changed expiry within the five-day correction window. | Count alternatives for each A and each B. Accept only a unique choice in both directions. |
| Cross-ZIP renewal | Renewal within seven days before/after prior expiry, with later expiry. | Accepted same-ZIP links have priority; remaining cross-ZIP links still need unique matches in both directions. |
| Unresolved alternatives | More than one eligible continuation on either side. | Leave those connections unresolved. A rejected connection does not delete either license. |

The windows are practical heuristics, not verified identities. A timing overlap can be a revision or a separate dog. ZIP is stronger evidence through priority, not an absolute requirement.

**Source:** `dog-names.qmd` → `find-same-zip-renewals`.

```r
renewal_window_days <- 30

license_pairs_after_term_changes |>
  filter(zipcode_a == zipcode_b,
         license_expiry_date_b > license_expiry_date_a,
         days_from_expiry >= -renewal_window_days,
         days_from_expiry <= renewal_window_days) |>
  mutate(link_reason = "renewal in same ZIP") ->
  possible_same_zip_renewals

possible_same_zip_renewals |>
  select(name, zipcode_a, days_from_expiry,
         license_expiry_date_a, license_issue_date_b) |>
  preview()
```

**Source:** `dog-names.qmd` → `count-same-zip-successors`.

```r
same_zip_candidates |>
  group_by(source_row_id_a) |>
  mutate(possible_successors = n()) |>
  ungroup() ->
  same_zip_successor_counts
```

**Source:** `dog-names.qmd` → `review-same-zip-competition`.

```r
same_zip_successor_counts |>
  group_by(source_row_id_b) |>
  mutate(possible_predecessors = n()) |>
  ungroup() |>
  mutate(link_accepted = case_when(
    possible_successors > 1 ~ FALSE,
    possible_predecessors > 1 ~ FALSE,
    .default = TRUE
  )) ->
  same_zip_links

same_zip_links |>
  count(link_reason, link_accepted, name = "candidate_pairs")

same_zip_links |>
  filter(link_accepted) ->
  accepted_same_zip_links
```

**Illustrative competition:** if A can connect to B or C, A has two possible successors. Even if each B/C has only A as a predecessor, neither connection is accepted under the uniqueness rule. Conversely, two possible As for one B are also unresolved. This prevents an arbitrary first-row choice.

### B4. Assemble only the connections already accepted
The grouping stage makes no new renewal or revision judgments. It passes group labels along accepted connections. SCOOPER demonstrates why one pass is insufficient: 54311 receives 5954's group; the replaced record 52219 receives 54311's group. A second pass carries 5954 to 52219.

| Source record | Starting group | After first round | After second round |
| --- | ---: | ---: | ---: |
| 5954 | 5954 | 5954 | 5954 |
| 54311 | 54311 | 5954 | 5954 |
| 52219 | 52219 | 54311 | 5954 |

These numbers identify source rows, not ZIPs. The repeated operation uses table lookups; the loop is additional programming syntax and should be explained explicitly rather than represented as a course-taught technique.

**Source:** `dog-names.qmd` → `look-up-license-group-updates`.

```r
group_assignments |>
  left_join(license_groups_table,
            by = c("group_source_row" = "source_row_id")) |>
  select(source_row_id, proposed_group = license_group) ->
  group_updates

group_updates |>
  filter(source_row_id %in% scooper_source_rows)
```

**Source:** `dog-names.qmd` → `apply-one-license-group-round`.

```r
license_groups_table |>
  left_join(group_updates, by = "source_row_id") |>
  mutate(next_group = case_when(
    is.na(proposed_group) ~ license_group,
    .default = proposed_group
  )) ->
  groups_reviewed

groups_reviewed |>
  filter(source_row_id %in% scooper_source_rows) |>
  select(source_row_id, license_group, proposed_group, next_group)
```

The notebook counts changed group assignments, retains the next groups, and repeats those same operations while the count is above zero (`repeat-license-group-updates`). Once groups are stable, attach them to licenses and select the earliest observed license:

**Source:** `dog-names.qmd` → `estimate-individual-dogs`.

```r
licenses_grouped |>
  group_by(license_group) |>
  slice_min(order_by = license_issue_date, n = 1, with_ties = FALSE) |>
  ungroup() ->
  dogs_consolidated
```

The earliest observed ZIP is a proxy for location closer to naming. It is not necessarily the dog's first-ever license or its naming location, and neighborhood income is not measured owner income. Source correspondence remains available. The finished table contains 96,810 estimated dogs. The appendix compares alternative identity rules; section 7 shows their effect on the average-year result. Neither a stable mean nor a deterministic rule proves individual identities.

**What Shweta needs from B:** the row meaning, retained ZIP, matching format and limitations. Please flag an actual error or downstream incompatibility; there is no request to substitute a second dog-preparation pipeline.

## C. Baby-name references and the dog handoff
**Status: settled in Aslan's contribution.** SSA records are national name statistics for 1880–2019. They are not NYC household records. All measures are prepared independently of income, then attached to each dog by formatted name.

### C1. Build annual and decade references
Read all annual files with `read_csv(ssa_file_paths, ..., id = "source_file")`, recover the year, assign its decade, and apply the same name format as dogs. Aggregate birth counts across years and sex categories for each name/decade. Rank within a decade by descending count, breaking tied counts alphabetically, then retain ranks 1–100. This yields exactly 100 names per complete decade.

**Source:** `baby-names.qmd` → `count-baby-names`.

```r
baby_names_yearly_prepared |>
  group_by(name, decade) |>
  summarise(births = sum(births)) |>
  ungroup() ->
  ssa_decade_counts

ssa_decade_counts |>
  preview()
```

**Source:** `baby-names.qmd` → `rank-baby-names`.

```r
ssa_decade_counts |>
  group_by(decade) |>
  arrange(desc(births), name, .by_group = TRUE) |>
  mutate(rank = row_number()) |>
  ungroup() ->
  baby_names_rank_by_decade_prepared

baby_names_rank_by_decade_prepared |>
  filter(rank <= 5)
```

### C2. Four measures, four different meanings
| Reference output | What a row represents | Interpretation |
| --- | --- | --- |
| `baby_names_top100_by_decade_prepared` | Name and qualifying decade | Every decade in which the name reaches the top 100. |
| `baby_names_peak_birth_count_decade` | Name and peak-count decade | The most births bearing that name; retain tied maxima. |
| `baby_names_best_rank_decade` | Name and highest-ranked decade | The lowest numerical rank across decades; retain tied best positions. |
| `baby_names_average_birth_year` | Name and weighted mean year | Average across published births with that name. |

The reference variable retains `best_rank` in its identifier; reader-facing wording is “highest-ranked.” Peak count and highest rank can differ. A weighted average can fall between periods of popularity rather than at a peak. The annual prepared table and full ranked table remain available for inspection; these references are deliberate summaries, not redundant copies.

**Source:** `baby-names.qmd` → `baby-name-peak-count-decade`.

```r
baby_names_rank_by_decade_prepared |>
  group_by(name) |>
  slice_max(order_by = births, n = 1, with_ties = TRUE) |>
  ungroup() |>
  select(
    name,
    peak_birth_count_decade = decade,
    peak_birth_count = births
  ) ->
  baby_names_peak_birth_count_decade

baby_names_peak_birth_count_decade |>
  preview()
```

**Source:** `baby-names.qmd` → `weight-baby-name-years`.

```r
baby_names_yearly_prepared |>
  mutate(birth_year_total = year * births) ->
  baby_names_weighted_years

baby_names_weighted_years |>
  select(name, year, births, birth_year_total) |>
  preview()
```

**Source:** `baby-names.qmd` → `total-weighted-baby-name-years`.

```r
baby_names_weighted_years |>
  group_by(name) |>
  summarise(
    birth_year_total = sum(birth_year_total),
    total_births = sum(births)
  ) |>
  ungroup() ->
  baby_names_year_totals

baby_names_year_totals |>
  preview()
```

**Source:** `baby-names.qmd` → `average-baby-name-birth-year`.

```r
baby_names_year_totals |>
  mutate(average_birth_year = birth_year_total / total_births) |>
  select(name, average_birth_year) ->
  baby_names_average_birth_year

baby_names_average_birth_year |>
  preview()
```

**Illustrative arithmetic:** 10 births in 1950 and 30 in 2000 give `(10 × 1950 + 30 × 2000) / 40 = 1987.5`. Averaging the two years equally gives 1975 and ignores how many births occurred. The actual notebook uses ALICE and OLIVER to compare these histories visually, including total recorded births on a separately labeled axis. The unweighted average is explanatory, not another exported measure.

### C3. Attach measures without multiplying dogs
Recognition starts with one row per distinct SSA name marked TRUE. Left-join on name to preserve every dog; replace absent recognition with FALSE. Dog sex and birth year do not restrict matching: the question concerns the history of the name itself.

For multi-decade references, collect the decades into a list for each name before joining. A dog can then have several decades in one cell while remaining one row in the handoff. Later analyses temporarily unnest the list when counting dog–decade matches.

```r
baby_names_top100_by_decade_prepared |>
  arrange(name, decade) |>
  group_by(name) |>
  summarise(top100_decades = list(decade)) |>
  ungroup() ->
  baby_names_top100_decade_lists
```

**Illustrative handoff:** dog 101 named ALICE has `name_appears_in_ssa = TRUE` and a list of top-100 decades; dog 205 with an absent name has FALSE and no matching history. A recognized name that never reaches the top 100 still has TRUE, an empty top-100 match and its other historical measures. These are different situations.

The completed `dogs_with_baby_name_measures` preserves all 96,810 dogs: 77,722 recognized, 19,088 unrecognized. It contains dog fields, recognition, top-100/peak/highest-ranked decade lists and average baby birth year. The lower recognized count in final income comparisons reflects later geographic/income exclusions, not a changed recognition definition.

## D. Income preparation: concrete recommendations for Shweta
**Status: Aslan-supported candidate, pending Shweta's acceptance or changes.** The first preparation guide remains the detailed comparison with her original code. This section identifies the handoff needed by the shared analysis and the specific response requested now.

| Recommendation | Why and expected result | Response requested |
| --- | --- | --- |
| Use saved inputs; remove acquisition fallbacks from the walkthrough. | Reproduce the same snapshots without mixing download failures into preparation. | Confirm input provenance and that the saved versions are appropriate. |
| Select supplied ZCTA; separate conversion and special-code cleanup. | No need to reconstruct an identifier already supplied; make transformations explainable. | Check source-code interpretation. |
| Keep capped income distinct from missing income. | Numeric income is NA, status says “$250,000 or more”; no invented exact amount or extra lower-bound column. | Confirm this representation. |
| Remove the display label built from raw special codes. | Strings such as negative sentinels ± negative sentinels are not income descriptions. | Accept removal or propose a label from cleaned values. |
| Finish with one `zip_income` lookup and name `zipcode` once. | Resolve ZIP → ZCTA → income before handing the table to final analysis. | Confirm one row per ZIP and the supplied fields. |
| Keep purposeful borough/status/mapping previews. | Demonstrate preparation without repetitive diagnostics or deeply nested text-building code. | Identify any essential diagnostic that should remain. |
| Supply fixed income bands in preparation. | Depends on income alone; capped areas enter the highest band. | Confirm compatibility with the shared comparison. |

**Code style to preserve:** use small pipelines with one explainable purpose, descriptive field/table names, course-demonstrated table operations where practical, and previews that expose the changed values. Use `tribble()` for constructed examples and `str_glue()` for text interpolation. Explain necessary additional syntax explicitly. Helpers should not conceal the central wrangling decisions; the guide is not asking for a style-only rewrite of already understandable code.

### D1. Preserve the meaning of special income values
**Source:** `income-areas.qmd` → `clean-income-special-values`.

```r
income_numbers |>
  mutate(
    income_status = case_when(
      income < 0 ~ "no estimate",
      income == 250001 ~ "$250,000 or more",
      .default = "estimate"
    )
  ) |>
  mutate(
    income = case_when(
      income_status == "estimate" ~ income,
      .default = NA_real_
    ),
    income_margin_of_error = case_when(
      income_margin_of_error < 0 ~ NA_real_,
      .default = income_margin_of_error
    )
  ) ->
  income_clean
```

Status is recorded before numeric codes are replaced, so capped and unavailable income remain distinguishable. Ordinary estimates retain their numeric values; a negative margin-of-error code becomes missing. The geographic mapping does not acquire a confidence interval: the uncertainty concerns the Census income estimate.

### D2. One lookup is the handoff
**Source:** `income-areas.qmd` → `prepare-zip-income`.

```r
zip_areas |>
  left_join(area_income_grouped, by = "zcta") |>
  select(
    zipcode,
    zcta,
    borough,
    in_nyc,
    income,
    income_margin_of_error,
    income_status,
    income_group,
    income_cv,
    income_reliability
  ) ->
  zip_income
```

Several ZIPs can share one ZCTA and income estimate. Keeping ZCTA makes that source relationship inspectable. The lookup keeps out-of-scope rows and supplies `in_nyc`; final analysis joins first so it can distinguish and report exclusions before applying the geographic selection.

### D3. An unresolved source-quality question
The candidate still calculates relative sampling uncertainty: `income_cv = (income_margin_of_error / 1.645) / income`. The 15% and 30% thresholds match [Housing Assistance Council guidance](https://www.ruraldatacentral.org/Content/DataReliability), which is a plausible precedent, not evidence of where this implementation came from. **Shweta: can you confirm the source you intended, then cite it beside the categories?**

Also decide whether the categorical wording should describe lower/moderate/higher relative sampling uncertainty instead of “reliable”/“unreliable,” and what useful source-quality summary to retain. Their removal has not been approved. “Cannot calculate” distinguishes unavailable precision from a judgment about trustworthiness; `income_status` separately distinguishes capped from unavailable income. These fields do not filter dogs. Counts in a reliability category do not establish that neighborhood comparisons are accurate.

## E. Shared analysis walkthrough
**Status: implemented for joint review.** Sections 1–7 show the calculation, output and review task for each comparison. These choices are approved by Aslan, not recorded as Shweta's agreement. The comparisons are already sufficient in scope; review correctness and interpretation before proposing additional analyses.

## 1. Start from the two prepared tables
### Files and contribution boundaries
- [Draft analysis PR #13](https://github.com/Barkonomics-DataWrangling/barkonomics-pet-names/pull/13): `aslan/shared-final-analysis`, the implementation for this review.
- [Aslan's preparation PR #11](https://github.com/Barkonomics-DataWrangling/barkonomics-pet-names/pull/11) and [Shweta's preparation PR #9](https://github.com/Barkonomics-DataWrangling/barkonomics-pet-names/pull/9): separate contribution branches, unchanged by the analysis work.
- [final-analysis.qmd](../final-analysis.qmd): includes dog–baby matching once, which includes dog and baby preparation; also includes income preparation once. All intermediate tables stay in memory.
- [income-areas.qmd](../income-areas.qmd): the proposed preparation interface derived from Shweta's work. Its adoption is still for joint review.

PR #13 currently targets Aslan's preparation branch to keep its review diff focused. It must not be merged into that preparation branch; retarget it to main after the preparation dependencies land.

| Input | One row | Fields used here |
| --- | --- | --- |
| `dogs_with_baby_name_measures` | One estimated dog | Source row, name, sex, birth year, breed, ZIP, SSA recognition, matching-decade lists and average baby-name year. |
| `zip_income` | One postal ZIP | Assigned ZCTA, geographic classification, income, income status and fixed income band. |

Several postal ZIPs may refer to one Census area. That is why the income lookup has one row per ZIP but later area summaries group by ZCTA.

**Review task:** Check that the proposed income handoff contains the fields Shweta expects and preserves the source meaning. Review the remaining reliability-category citation/wording question in income preparation separately; those categories do not filter dogs.

## 2. Attach income, report coverage, then select dogs
### Implemented join
```r
dogs_with_baby_name_measures |>
  left_join(zip_income, by = "zipcode") ->
  dogs_with_income

dogs_with_income |>
  select(source_row_id, name, zipcode, zcta, borough, in_nyc, income, income_status) |>
  preview()
```

The left join keeps all 96,810 prepared dogs and adds the matching lookup fields. Unmatched ZIPs remain visible with missing lookup information. It does not match on dog name, and it does not expand a dog across several ZIP rows.

### Population selected after the coverage report
| Category | Dogs | Treatment |
| --- | ---: | --- |
| NYC with ordinary income estimate | 95,950 | Retain. |
| NYC with capped income | 379 | Retain in the highest band; numeric income remains missing. |
| NYC with unavailable income | 18 | Exclude from income comparisons. |
| Outside the NYC rule | 410 | Exclude on geographic scope. |
| ZIP absent from saved crosswalk | 53 | Exclude without guessing a replacement. |

The selected table has **96,329 dogs**. The notebook shows source-record examples and percentages for all 481 exclusions before filtering. Restoring leading zeros would recover no additional NYC matches in this snapshot.

```r
dogs_with_income |>
  filter(in_nyc) ->
  dogs_in_nyc
```

```r
dogs_in_nyc |>
  filter(income_status %in% c("estimate", "$250,000 or more")) ->
  dogs_for_income_comparison

dogs_for_income_comparison |>
  select(source_row_id, name, zipcode, zcta, income, income_status, income_group) |>
  preview()
```

Filter using income status rather than `drop_na(income)`: capped estimates lack exact numeric income but still have usable band information.

### Income bands supplied by preparation
| Area median household income | Dogs | ZCTAs |
| --- | ---: | ---: |
| Under $50,000 | 9,756 | 24 |
| $50,000–under $100,000 | 43,044 | 92 |
| $100,000–under $150,000 | 26,278 | 43 |
| $150,000 or more | 17,251 | 22 |

These are fixed descriptive dollar bands. No area is excluded merely for having few dogs, and dogs—not areas—receive equal weight in band calculations.

**Review task:** Inspect the coverage examples and geographic definition, and identify any source-specific reason the proposed treatment should change. The exclusion counts show coverage, not a proof that excluded dogs would have identical patterns.

## 3. Compare top-100 decades and overall recognition
### What the decade calculation counts
First count all selected dogs in each income band. Then temporarily expand the top-100 decade list so each matching dog–decade pair has a row. A dog can match several decades, but contributes only once within each decade.

```r
dogs_for_income_comparison |>
  count(income_group, name = "dogs_in_income_group") ->
  income_group_dog_counts

income_group_dog_counts
```

```r
dogs_for_income_comparison |>
  select(source_row_id, income_group, top100_decades) |>
  unnest(top100_decades) |>
  rename(decade = top100_decades) ->
  dog_decade_matches

dog_decade_matches |>
  preview()
```

```r
dog_decade_matches |>
  count(income_group, decade, name = "dogs_with_top100_name") ->
  income_group_decade_counts
```

```r
income_group_decade_counts |>
  left_join(income_group_dog_counts, by = "income_group") |>
  mutate(share_with_top100_name = dogs_with_top100_name / dogs_in_income_group) ->
  income_group_decade_shares

income_group_decade_shares |>
  preview()
```

A dog with no decade matches disappears from the temporary match table, but stays in the denominator counted before expansion. The percentages across decades do not sum to 100% because the lists overlap.

![Top-100 decade matches by income band](analysis-review-assets/top100-decades.png)

The higher-income bands have more matches to the earlier lists, with consistent ordering from the 1880s through the 1940s. The lines become much closer for later decades. This is the lead finding because it shows the historical shape rather than reducing it to one average.

### Why show recognition separately?
```r
dogs_for_income_comparison |>
  group_by(income_group) |>
  summarise(
    dogs_in_income_group = n(),
    dogs_with_ssa_name = sum(name_appears_in_ssa)
  ) |>
  ungroup() ->
  income_group_recognition_counts

income_group_recognition_counts |>
  mutate(recognized_name_share = dogs_with_ssa_name / dogs_in_income_group) ->
  income_group_recognition_shares

income_group_recognition_shares
```

![Overall SSA recognition by income band](analysis-review-assets/name-recognition.png)

Recognition rises from 78.0% to 82.3% across the income bands. Both charts use all selected dogs as denominators. The recognition chart helps explain why one band's decade profile might generally be higher. Recognition means appearing in the published reference; it does not require a top-100 position.

**Review task:** Check whether the code and labels make the denominator and multiple-decade matches clear. Read the historical pattern alongside overall recognition rather than treating every difference as a difference in name age.

## 4. Summarize historical name years with equal weight per dog
Baby preparation already calculates a name's average year weighted by published baby births. Here each recognized dog contributes one copy of its name's value. We do not apply baby-birth weights again across dogs.

```r
dogs_for_income_comparison |>
  select(source_row_id, name, income_group, average_baby_birth_year) |>
  drop_na(average_baby_birth_year) ->
  dogs_with_average_name_year

dogs_with_average_name_year |>
  preview()
```

```r
dogs_with_average_name_year |>
  group_by(income_group) |>
  summarise(
    dogs_with_average_year = n(),
    mean_baby_birth_year = mean(average_baby_birth_year),
    lower_quartile_year = quantile(average_baby_birth_year, probs = 0.25),
    upper_quartile_year = quantile(average_baby_birth_year, probs = 0.75)
  ) |>
  ungroup() ->
  income_group_average_years

income_group_average_years
```

![Mean historical name year and middle 50% by income band](analysis-review-assets/average-name-year.png)

Across the four bands, mean name years are **1985.4, 1983.0, 1980.1 and 1978.3**. The low-to-high difference is about **7.1 years**. The horizontal intervals show the middle 50% of dog-level values, not confidence intervals. Their overlap is substantial.

This comparison covers 77,360 recognized dogs. Unrecognized dogs remain in the main comparison table but cannot supply a historical name year.

**Review task:** Check the distinction between weighting historical births to characterize a name and counting dogs equally when comparing neighborhoods. Treat the mean as a supporting summary of the decade pattern, not a replacement for it.

## 5. Inspect individual areas and the fitted line
The notebook groups recognized dogs by ZCTA and averages their name-year values. Each point shows an area's average; its size shows recognized-dog count. Small areas remain visible.

```r
dogs_for_income_comparison |>
  filter(name_appears_in_ssa) |>
  group_by(zcta, income, income_status, income_group) |>
  summarise(
    recognized_dogs = n(),
    mean_baby_birth_year = mean(average_baby_birth_year)
  ) |>
  ungroup() ->
  area_name_years

area_name_years |>
  preview()
```

![Area name-year averages and equal-dog-weighted regression](analysis-review-assets/area-regression.png)

The numeric-income panel contains 177 areas and 77,049 recognized dogs. Three capped-income areas contain another 311 recognized dogs. Their horizontal spacing is categorical, not a numeric income position. All panels use the same vertical and size scales.

### How the line preserves equal weight per dog
```r
areas_with_numeric_income |>
  mutate(income_in_50000s = income / 50000) ->
  areas_for_regression

lm(
  mean_baby_birth_year ~ income_in_50000s,
  data = areas_for_regression,
  weights = recognized_dogs
) ->
  income_name_year_model

coef(income_name_year_model) ->
  income_line_coefficients

income_year_change_per_50000 <- income_line_coefficients[["income_in_50000s"]]
income_year_change_per_50000
```

The slope is **−2.758 name-years per $50,000** of area income. Giving each area its recognized-dog count as a weight produces the same slope and intercept as an equal-weight fit to individual dogs; that equality was checked. The capped areas remain outside this fit because their exact incomes are unavailable, while remaining in the income-band comparisons. No confidence ribbon or p-value is reported.

The line describes an association. The dots show the variation it leaves unexplained. The unusually early area averages at ZCTAs 11005 and 10162 come from only four and 19 recognized dogs, respectively; they are retained with correspondingly small points.

**Review task:** Check the numeric-income subset, weighting and units of the slope. Review the observed scatter before deciding how strongly to phrase the relationship; this review does not require further models.

## 6. Compare historical definitions and explain the 1920s peak
Peak birth-count decade means the decade with the most published births bearing a name. Highest-ranked decade means the decade with its strongest rank against other names. Both comparisons use recognized dogs as their denominator and preserve all tied decades.

![Peak-count and highest-ranked decade comparisons](analysis-review-assets/peak-decade-comparison.png)

Only 281 recognized dogs have tied peak-count decades, and 538 have tied highest-ranked decades. The notebook reports ties by band. A dog counts once in every tied decade; percentages summed across decades may exceed 100%.

The 1920s peak contains 8,794 dogs across 760 names. Its five largest contributors—LOLA, ROSIE, RUBY, OLLIE and JACK—account for 20.2% of that peak. It is not caused by a single name.

| LOLA baby-name decade | Published births |
| --- | ---: |
| 1910s | 11,814 |
| 1920s | 14,746 |
| 1930s | 10,456 |
| 2010s | 13,900 |

All 609 dogs named LOLA contribute to the 1920s point because that is its maximum. Its substantial 2010s use does not contribute to this peak-count chart. This explains why selecting maxima produces a sharper profile than the underlying histories.

**Review task:** Check that the two definitions and their limitations are clear. These charts support interpretation of the existing analysis; they are not additional questions that need new datasets.

## 7. What changed under alternative dog-consolidation rules?
This is a diagnostic check of the average-name-year comparison, not another main-report comparison. It reruns the eight alternative rule sets already described in the preparation appendix and then applies the same geographic selection, income bands and equal-dog means.

| Rule set | Selected NYC dogs | Lowest-band mean year | Highest-band mean year | Difference in years |
| --- | ---: | ---: | ---: | ---: |
| Adopted rule | 96,329 | 1985.396 | 1978.331 | 7.064 |
| Narrow | 98,217 | 1985.380 | 1978.312 | 7.069 |
| Renewals only | 96,441 | 1985.418 | 1978.324 | 7.094 |
| No priority: 5-day corrections | 96,390 | 1985.409 | 1978.333 | 7.076 |
| Wider renewals | 93,720 | 1985.450 | 1978.382 | 7.068 |
| Broad renewals | 93,417 | 1985.442 | 1978.377 | 7.065 |
| No priority: 1-day corrections | 96,426 | 1985.415 | 1978.322 | 7.092 |
| No priority: 7-day corrections | 96,382 | 1985.409 | 1978.333 | 7.076 |
| No priority: 14-day corrections | 96,340 | 1985.405 | 1978.335 | 7.070 |

The selected population ranges from 93,417 to 98,217 dogs. The lowest-minus-highest income mean-year difference remains about 7.1 years: 7.065–7.094 across the eight alternatives, versus 7.064 for the adopted rule. The mean years remain progressively earlier across all four bands in every tested scenario.

These alternatives omit the adopted term-revision and same-ZIP priority stages, so they compare complete alternative rule sets, not just individual window changes. This result supports the stability of the average-year comparison under the tested choices. It does not verify individual identities or establish that every plotted comparison is equally insensitive; the regression and every decade curve were not rerun here. Detailed preparation sensitivity stays in the appendix.

**Review task:** Use this as context for the identity assumption, not as a confidence interval. The observed stability does not require adding more rules or exceptions.

## 8. Finish the assignment across four frameworks
The R analysis is a review checkpoint. Python pandas, DuckDB SQL and Excel Power Query implementations remain to be completed. The [course template](https://howisonlab.github.io/datawrangling/current/project_examples/final_project_template.html) organizes the report by workflow step, with one shared explanation and synchronized framework tabs containing code or Excel steps/screenshots and the resulting data.

| Step | Behavior to preserve |
| --- | --- |
| Read and clean licenses | Same saved input, missing-name handling, approximate-age cutoff, name formatting and source-row correspondence. |
| Consolidate licenses | Same revision/renewal rules, same-ZIP priority, handling of competing links and earliest retained record. This is the most involved translation. |
| Prepare baby-name references | Same years, decade totals, ranking, ties and historical measures. |
| Match dogs and baby names | Same recognition and matches, retaining every dog once in the finished handoff. SQL/Excel may use a separate dog–decade relation instead of list columns. |
| Prepare income | Same geographic lookup, income codes, capped status, NYC classification and bands. |
| Join and select dogs | Same ZIP join, coverage counts and exclusion decisions. |
| Calculate and present comparisons | Same denominators, equal-dog weighting, name-history measures and regression input population. |

Each framework should implement the relevant transformations rather than start from R's finished tables. Compare row counts, identities and meaningful values at each handoff; equivalent meaning matters more than identical internal table layouts. Explain where a framework combines steps differently. Work through the complex translation steps together.

The R review report includes the template's setup, input examples, a provisional joint challenge account and Aslan's learning account. Remaining assembly includes Excel documentation, Shweta's learning account, joint review of the challenge account, and the complete four-framework render.

## F. Reply sheet: specific requests and genuinely open agreements
Please respond using the request IDs below. For an adjustment, name the file/chunk or example, describe the proposed change and explain why. An agent can walk through the cited sections one at a time; it should preserve contribution boundaries and not merge branches or treat a question as approval.

| Request | Please inspect or do | What we need back |
| --- | --- | --- |
| R1 — Income handoff | D1–D2 and `income-areas.qmd`: source codes, supplied ZCTA, one ZIP lookup, capped/missing distinction and fixed bands. | Accept the candidate or list concrete changes to the mapping/schema. |
| R2 — Preparation clarity | D's recommendation table and first preparation guide: saved inputs, readable stages, labels and useful previews. | Accept/adjust each remaining recommendation; identify any essential behavior lost. |
| R3 — Precision categories | D3: confirm where 15%/30% came from and how the categories should be described. | Source citation, wording choice and intended reporting purpose. No automatic removal or filtering. |
| R4 — Integrated calculation | Sections 2–6: coverage, list expansion, denominators, capped-area panel and equal-dog regression weights. | Any calculation/source-handling problem; otherwise confirm these shared choices. |
| R5 — Findings | Top-100 chart first, then recognition, mean year, area scatter and alternate measures. | Agree wording or propose specific edits. Keep neighborhood versus owner income and denominator limitations beside the results. |
| R6 — Remaining implementations | Section 8: Python pandas, DuckDB SQL and Excel Power Query, including consolidation and list relationships. | Agree who handles which component/framework, the first checkpoint, and how equivalent outputs will be verified. Assignments are not made on anyone's behalf. |
| R7 — Integration and submission | A1–A2: accepted preparation changes, PR dependencies, template assembly and final render. | Agree where accepted income edits land and who performs the reviewed integration; divide screenshots, setup, personal learning/challenge statements and disclosure work. |

### What is not waiting for another design decision
Aslan's preparation ownership, selected baby-name period and measures, full-name matching, one-row-per-dog handoff and notebook include structure are settled in his contribution. The shared implementation uses equal dog weights, fixed dollar bands, retained capped areas, no minimum-area dog cutoff and no minimum baby-birth threshold. Their joint acceptance belongs in R4; the guide should not present those alternatives as an unmade choice by Aslan.

The final analysis already contains enough comparisons. More models or data sources are not a prerequisite to finishing this review. The sensitivity result is available in section 7; it is not an uncompleted request. Updating stale task notes is bookkeeping, not another research decision.

### Review order and completion
Read A, then B–C for the preparation walkthrough. Resolve R1–R3 against D. Review sections 2–7 and respond to R4–R5. Finally settle R6–R7. Work can continue asynchronously: record an unresolved question with its request ID rather than silently changing the meaning of a transformation.

This package is ready for review, not a claim that the assignment or joint approval is complete. The next version should incorporate agreed changes, verify equivalent framework outputs, and render the assembled report for both collaborators to inspect before submission.
