# Shared review slide source
Published deck: https://docs.google.com/presentation/d/115Z16VDpGHgd59mYtzupbJkYIeg417HGuU-mAw1jgQ0/edit

## Three kinds of review, not one approval request
REVIEW MAP

SETTLED IN ASLAN’S PREPARATION

```text
Dogs → name references → matching
Explain the code and handoff.
Flag a concrete error or incompatibility.
```

FOR SHWETA + JOINT REVIEW

Income candidate: accept / adjust / discuss.  
Shared results: verify and agree wording.  
Remaining frameworks: divide the work.

Guide A and reply sheet F separate ownership, recommendations and shared acceptance.

## Contribution branches remain separate
SETTLED STRUCTURE • Guide A1

CONTRIBUTION FLOW

```text
Aslan PR #11 ───────────────────┐
                               │
Shweta PR #9                    ├─ PR #13
  └─ income suggestions ────────┘
```

WHAT PR #13 CONTAINS

Aslan’s preparation checkpoint  
+ the reviewed income candidate  
+ shared analysis  
  
It does not adopt Shweta’s whole report.

PR #13 temporarily targets Aslan’s preparation. Land prerequisites in main, then retarget and inspect its diff. Do not merge #13 into preparation.

## Execution is a different map from Git history
SETTLED STRUCTURE • Guide A2

NOTEBOOK INCLUDES

```text
final-analysis.qmd
├─ dog-baby-matching.qmd
│  ├─ dog-names.qmd
│  └─ baby-names.qmd
└─ income-areas.qmd
```

WHAT MEETS IN MEMORY

One dog–baby table  
             +  
One ZIP–income lookup  
             ↓  
Join by zipcode in final analysis

Include each preparation once. Components run individually; the assembled report contains the full pipeline without importing finished CSVs.

## Clean licenses before comparing them
ASLAN PREPARATION • Guide B1

PREPARATION SEQUENCE

```text
Read → number source rows → rename
                 ↓
Count missing names → report → exclude
                 ↓
Check approximate age → format full names
```

OUTPUT AND ASSUMPTIONS

Age at issue: 0–25 years  
No bespoke birth-year repairs  
Uppercase; remove spaces/hyphens  
Retain source correspondence  
Then collapse exact repeated licenses

The age cutoff is a judgment call. Year subtraction is approximate. Reporting exclusions precedes discarding them.

## A and B are licenses, not issue and expiry
ASLAN PREPARATION • Guide B2

ACTUAL PAIR-BUILDING CODE

```text
license_records_a |>
  inner_join(
    license_records_b,
    by = c("name", "sex",
           "birth_year", "breed"),
    suffix = c("_a", "_b"),
    relationship = "many-to-many"
  ) -> license_pairs
```

TWO RECORDS → FOUR PAIRS

Illustrative source rows: 101, 205  
  
101 → 101    self-comparison  
101 → 205    forward comparison  
205 → 101    reverse comparison  
205 → 205    self-comparison

Filter B issue date > A issue date to keep the forward pair. This orders candidates; renewal and correction rules still decide whether to connect them.

## Make connection decisions in ordered stages
ASLAN PREPARATION • Guide B3

RULE → OUTPUT

```text
1. Likely term revision → replacement
Same ZIP, ≤14 days, later expiry year

2. Same ZIP → accepted continuations
Renewal ±30 days; correction ≤5 days

3. Cross ZIP → remaining renewals
Renewal ±7 days; same-ZIP priority
```

WHAT THESE RULES REQUIRE

All pairs match name, sex, breed, year.  
  
Term revisions also share expiry month/day.  
  
Each accepted pair must be unique in both directions.

Replaced licenses remain traceable. Rejected connections do not delete licenses. The windows are practical heuristics, not verified identities.

## A branching candidate is left unresolved
ASLAN PREPARATION • Guide B3

ILLUSTRATIVE CANDIDATES

```text
                 ┌── B
A ────────────────┤
                 └── C

A has 2 possible successors.
B and C each have 1 predecessor.
```

WHAT THE CODE COUNTS

Group by A → count alternatives.  
Group by B → count alternatives.  
  
Accept only if both counts are 1.  
  
Here: accept neither connection.

A unique candidate on only one side is insufficient. The rule avoids choosing whichever matching row happens to appear first.

## Grouping collects already accepted connections
ASLAN PREPARATION • Guide B4

SCOOPER: ACTUAL SOURCE ROWS

```text
Record     Start     Round 1   Round 2
5954       5954      5954      5954
54311      54311     5954      5954
52219      52219     54311     5954
```

WHY REPEAT?

54311 takes 5954’s group.  
52219 takes 54311’s group.  
  
The second round carries 5954 through to 52219.  
Stop when no group changes.

These are source-row IDs, not ZIPs. The loop adds no matching rules: it repeats the table lookups for connections already accepted.

## The earliest observed license supplies dog fields
ASLAN PREPARATION • Guide B4

ACTUAL SELECTION CODE

```text
licenses_grouped |>
  group_by(license_group) |>
  slice_min(
    order_by = license_issue_date,
    n = 1,
    with_ties = FALSE
  ) |>
  ungroup() -> dogs_consolidated
```

WHY THE EARLIEST ZIP?

A proxy for location closer to naming.  
  
Not necessarily the first-ever license or actual naming location.  
  
Output: 96,810 estimated dogs.

Source correspondence remains available. Sensitivity examines alternative identity rules; it does not verify which records are the same dog.

## Baby-name preparation branches into four measures
ASLAN PREPARATION • Guide C1–C2

ONE PREPARED HISTORY

```text
Annual records, 1880–2019
          ↓
Name × decade birth totals
          ↓
Rank within each decade
          ↓
Top-100 / peak-count / highest-rank
```

FOUR QUESTIONS

Top 100: which decades qualify?  
Peak count: when most births?  
Highest rank: strongest relative position?  
Weighted year: average across births?  
  
Keep tied peak/rank decades.

The weighted-year reference branches from annual records. Names combine sex categories; national histories are attached by formatted name.

## A weighted year gives each recorded birth a vote
ASLAN PREPARATION • Guide C2

ILLUSTRATIVE CALCULATION

```text
Year     Births     Year × births
1950       10            19,500
2000       30            60,000

79,500 / 40 = 1987.5

Equal-year average = 1975
```

THREE VISIBLE CODE STEPS

Multiply year by births.  
Sum weighted years and births by name.  
Divide the two totals.  
  
An average need not be a peak year.

The notebook demonstrates the actual histories with ALICE and OLIVER. The unweighted average is explanatory and is not added to the dog handoff.

## List-columns preserve one row per dog
ASLAN PREPARATION • Guide C3

ACTUAL REFERENCE CONSTRUCTION

```text
baby_names_top100_by_decade_prepared |>
  arrange(name, decade) |>
  group_by(name) |>
  summarise(
    top100_decades = list(decade)
  ) |>
  ungroup() ->
  baby_names_top100_decade_lists
```

THEN JOIN ON NAME

One reference row per name.  
Attach its list to every matching dog.  
  
All 96,810 dogs remain:  
77,722 recognized  
19,088 unrecognized

Recognition, top-100 membership and other measures are distinct. A recognized name can have no top-100 decades. Income is attached later.

## The income candidate is for Shweta’s review
PROPOSED FOR SHWETA • Guide D

RECOMMENDED PREPARATION

```text
Saved crosswalk + Census snapshot
                 ↓
Supplied ZCTA; readable cleanup steps
                 ↓
ZIP → ZCTA → income + status + band
                 ↓
One zip_income row per postal ZIP
```

R1–R2: PLEASE CHECK

Confirm source codes and mapping.  
Accept/adjust the unified handoff.  
Remove raw-sentinel display labels.  
Retain useful mapping/status previews.  
Identify any essential behavior lost.

Shweta’s branch remains her submitted contribution. The suggestion branch illustrates an alternative; adoption is not assumed.

## Record income status before replacing special codes
PROPOSED FOR SHWETA • R1

CANDIDATE CODE EXCERPT

```text
income_status = case_when(
  income < 0 ~ "no estimate",
  income == 250001 ~ "$250,000 or more",
  .default = "estimate"
)
```

MEANING AFTER CLEANUP

Ordinary → number + estimate  
Capped → NA + $250,000 or more  
Unavailable → NA + no estimate  
  
Capped areas retain the highest band.

Do not invent $250,001 as exact income. Numeric missingness alone cannot distinguish capped and unavailable estimates. See D1 for both cleanup steps.

## One source-quality decision genuinely remains open
OPEN SOURCE / WORDING • Guide D3

CALCULATION ALREADY PRESENT

```text
CV = (90% margin of error / 1.645)
                  / income

Current categories use 15% and 30%.

Missing inputs → cannot calculate.
```

R3: PLEASE CONFIRM

HAC guidance uses these boundaries.  
Is that the intended source? Cite it.  
  
Agree category wording and purpose.  
Removal has not been approved.

These describe income sampling precision, not ZIP-mapping accuracy. They do not filter dogs. The proposed labels describe relative uncertainty.

## Concrete replies will let us reconcile asynchronously
REPLY SHEET • Guide F

R1–R3: INCOME PREPARATION

```text
R1  Confirm mapping, codes and handoff.
R2  Accept/adjust clarity recommendations.
R3  Confirm precision source and labels.
```

R4–R5: SHARED RESULTS

R4  Check populations, denominators,  
       capped handling and dog weighting.  
R5  Agree findings or propose exact wording.

Reply with the request ID, file/chunk or example, and a specific adjustment or question. Agreement with one request does not authorize merging branches.

## Remaining work needs owners and checkpoints
OPEN WORK ALLOCATION • Guide F

R6: FRAMEWORK IMPLEMENTATIONS

```text
Python pandas
DuckDB SQL
Excel Power Query

Agree component owners and checkpoints.
Check equivalent outputs at each handoff.
```

R7: INTEGRATION + SUBMISSION

Where accepted income edits land  
Reviewed prerequisite merges  
Retargeting shared analysis PR  
Template, screenshots and setup  
Personal learning/challenge statements

Do not start from R’s finished tables. Consolidation needs a translation plan; SQL may use a dog–decade relation where R uses a list-column.

## Retained analysis walkthrough
The existing table handoff, coverage, bands, unnest example, five results charts, LOLA example, sensitivity comparison and four-framework template slide remain between preparation review and the final reply sheet. See the detailed guide sections 1–8 for their code and explanations.
