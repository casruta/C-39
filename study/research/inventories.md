# Four inventories answer four different questions

**No national count of all new proposals can be recovered by combining these sources.** The natural resources list counts active investments. Federal records count assessments, the B.C. file counts listings and Alberta’s history follows monthly project identifiers. Even perfect name matching would miss proposals that left before the first surviving record. The [independent audit](../review/verification/registry.md) recomputed 10,029 data cells across 30 tables from 212 original files. [Source list](../sources/manifest.csv)

## National resource inventory

The revised 2025 inventory of Natural Resources Canada contains 474 active entries with a reported budget of C$636.589 billion. The [English and French workbooks](../sources/manifest.csv) match on all 474 IDs and costs. Use the workbook population for the geographical counts. The mapping files contain only 318 point and line features. Restricting a map to those features would silently discard 156 entries.

| Strictly above | Entries | Exactly at boundary and excluded | Share of 474 | Reported capital, C$ billions | Share of total value |
| ---: | ---: | ---: | ---: | ---: | ---: |
| C$100 million | 359 | 12 | 75.7% | 630.226 | 99.0% |
| C$250 million | 262 | 4 | 55.3% | 614.015 | 96.5% |
| C$500 million | 185 | 5 | 39.0% | 585.272 | 91.9% |
| C$1 billion | 106 | 8 | 22.4% | 526.681 | 82.7% |
| C$5 billion | 25 | 2 | 5.3% | 345.414 | 54.3% |

Across the 359 above C$100 million, 232 energy entries account for C$505.308 billion, 120 mining entries for C$121.637 billion and seven forest entries for C$3.281 billion. These are nominal estimates of construction budgets. A large investment does not necessarily have large incremental benefits. [All cuts and sectors](../results/national/thresholds.csv)

### Where the active investment was listed

| Province, territory or shared entry | Entries above C$100 million | Reported C$ billions |
| --- | ---: | ---: |
| Alberta | 80 | 202.488 |
| Ontario | 55 | 116.708 |
| British Columbia | 65 | 111.588 |
| Quebec | 73 | 67.662 |
| Newfoundland and Labrador | 13 | 52.180 |
| Saskatchewan | 33 | 32.580 |
| Nova Scotia | 13 | 21.076 |
| Manitoba | 5 | 8.214 |
| Shared | 3 | 5.350 |
| Yukon | 6 | 5.403 |
| Northwest Territories | 8 | 4.431 |
| New Brunswick | 4 | 1.936 |
| Nunavut | 1 | 0.610 |
| Prince Edward Island | 0 | 0.000 |

These are publisher geography labels. They do not allocate production, income, benefits or losses by residence. Shared projects enter once. Displayed amounts are rounded independently.

### What entered and left each edition?

The 111 additions in 2025 comprise 74 new listings, 21 returning listings and 16 entrants due to cost. The 289 labelled “no change” refer to a project classification. Matched costs rose in 50 and fell in 29, a net increase of C$12.063 billion. Across 384 paired values six crossed the C$100 million threshold from below or at the cut. No proposal date changes when an estimate is revised. [Cost pairs by status](../results/national/changes.csv)

| Inventory edition | Opening | Additions | Completed | Interrupted | Other removals | Closing | Interrupted budgets, reported C$ billions |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2016 | 487 | 85 | 56 | 62 | 33 | 421 | 78 |
| 2017 | 421 | 126 | 50 | 13 | 13 | 471 | 41 |
| 2018 | 471 | 99 | 80 | 37 | 35 | 418 | 77 |
| 2019 | 418 | 117 | 45 | 19 | 16 | 455 | 33 |
| 2020 | 455 | 105 | 59 | 25 | 17 | 459 | 64 |
| 2021 | 459 | 76 | 36 | 36 | 20 | 443 | 70.5 |
| 2022 | 443 | 89 | 32 | 27 | 3 | 470 | 86 |
| 2023 | 470 | 117 | 56 | 32 | 6 | 493 | 73.1 |
| 2024 | 493 | 163 | 54 | 49 | 49 | 504 | 28.7 |

Each row balances. The 2016 edition straddles the start date. From 2017–20, 94 interruptions combined suspensions and cancellations. The next four editions list 144 under wording that includes holds. In 2024 verification alone removed another 49 and completions removed 54. The 2025 stock and additions cannot recover missing exit reasons. A returning listing can later leave again. Adding these flows would double-count some projects. [Annual balance with price adjustments](../results/national/balance.csv) · [Wording groups](../results/national/updates.csv)

## Federal assessments and B.C. participation

The [federal extract](../results/registry/assessment-states.csv) contains 6,600 assessment records. It labels 5,079 completed, 1,173 in progress and 348 terminated. Completion means completion of the administrative process. A termination can reflect jurisdiction or a procedural change. Neither label establishes the physical fate of the asset. The latest update in these files is 22 September 2026.

The [B.C. extract](../results/registry/bc-involvement.csv) contains 648 listings including 44 without a reported cost. The source excludes cancelled listings. In 43 it records Indigenous involvement and in 20 a statement. Of 200 above C$100 million the corresponding counts are 32 and 15. These fields can motivate research into governance, agreements or position. Blank fields cannot establish non-participation, and a statement requires reading before assigning a stance. The source metadata dates to 1 December 2024.

## Alberta first listings and project histories

Across 141,647 monthly records, 113,006 had usable IDs, covering 3,739 projects. Following the [regional rules](../protocol/alberta.md) produced 1,301 broad-industry first proposals from January 2017 to November 2026. First cost was missing for 483. Of the rest 186 exceeded C$100 million, 12 equalled it and 620 were below it. With no assumption on missing amounts the eligible count is 186 to 669. A last-observed price rule gives 201 known entrants over the cut. These are different groups. [Coverage](../results/alberta/coverage.csv) · [Thresholds](../results/alberta/thresholds.csv) · [Movements](../results/alberta/movement.csv)

Through 2025 the first-appearance nominal count over C$100 million was 175. Holding the end date fixed and expressing earlier estimates in 2025 dollars yields 199 with the national CPI and 206 with the gross fixed capital formation price index. Both are broad proxies. A year of publication need not match the cost base. The national case analysis keeps the [first supported design](../results/cases/capital.csv) separate from these listing dates.

Of 123 entries with 48 months available, one exited in the first year. Months 13–48 show 11 cancellations, 32 completions, 76 without either label and three unresolved among 122. The range is 9.0–11.5% across the two extreme assignments of the three unresolved histories. Reclassifying three more conflicted histories as unresolved gives 7.4–12.3%. These are missing-data bounds, not confidence intervals. The separate 36-month window from first listing includes 134 files with six cancellations, 25 completions, 100 other histories and three unresolved. [Clock, sector and vintage sensitivity](../results/alberta/bounds.csv)

## Periods in office

The boundary is 14 March 2025. An event on that date belongs to the Carney period. A month or year spanning the boundary remains ambiguous. A project can have events under both governments. These periods organize the chronology. They do not identify a policy effect.

| Measurement | Before 4 November 2015 | Trudeau | Carney | Ambiguous |
| --- | ---: | ---: | ---: | ---: |
| [Case milestones](../results/cases/periods.csv) | 224 | 486 | 84 | 5 |
| [Actions, all actor categories](../results/cases/periods.csv) | 129 | 299 | 8 | 0 |
| [Federal assessments by start](../results/registry/assessment-states.csv) | 157 | 5,058 | 1,385 | 0 |
| Of those, currently labelled terminated | 55 | 267 | 26 | 0 |
| [Alberta first listings in the broad screen](../results/alberta/coverage.csv) | Outside frame | 1,139 | 153 | 9 |
| [Initial Alberta power rulings by issue](../results/auc/splits.csv) | Outside frame | 39 | 12 | 0 |

Of the 267 terminated assessment records that began in the Trudeau period, 74 had a last update under Carney. An update date is insufficient to date termination. In the Alberta power series the earlier period had 33 approvals, one partial approval and five refusals. The later period had eight, two and two. No Carney entrant can supply 48 months of follow-up. Durations, reporting lags and exposure to the outcomes differ sharply.

## Source acknowledgement

The source of the materials https://majorprojects.alberta.ca/. The use of these materials by the Canadian major projects study is done without any affiliation with or endorsement by the Government of Alberta. Reliance upon the Canadian major projects study’s use of these materials is at the risk of the end user.
