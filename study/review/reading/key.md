# Independent figure key

I calculated this key before opening the reader packages, captions, alt text or images. The comparison uses the four chart CSVs and PNGs identified by their SHA-256 prefixes below. The key addresses what each figure can show, how to read an example, and where an inference would exceed the evidence.

| Figure | Chart CSV | PNG |
| --- | --- | --- |
| 1 | `5a98c09a584f` | `5536ea889f22` |
| 2 | `7bc3ed2a63c9` | `b1f95b6a9b1f` |
| 3 | `f3daa1f6e870` | `f9eea66df87f` |
| 4 | `85441f826752` | `6faf9644f2af` |

## 1. Active resource projects

The 25 records with listed costs above $5 billion make up 5.3% of the 474 records and 54.3% of their total estimated capital cost. Natural Resources Canada's revised 2025 Major Projects Inventory covers active Canadian energy, mining and forest projects. It omits projects without cost estimates from the tally. Its 2025 estimates are approximate, in nominal Canadian dollars. The comparison uses the listed cost, which can differ from a first announcement. No inflation or population adjustment applies.

| Strict cut in CAD millions | Records above | Records exactly at cut, excluded | Share of records | Cost above cut in CAD millions | Share of listed cost |
| --- | --- | --- | --- | --- | --- |
| 100 | 359 | 12 | 75.7% | 630,226.310 | 99.0% |
| 250 | 262 | 4 | 55.3% | 614,014.844 | 96.5% |
| 500 | 185 | 5 | 39.0% | 585,271.787 | 91.9% |
| 1,000 | 106 | 8 | 22.4% | 526,680.887 | 82.7% |
| 5,000 | 25 | 2 | 5.3% | 345,413.600 | 54.3% |

Each row counts records once and the sets nest. Adding rows would count a large project repeatedly. The denominators are 474 and $636,589.064640250 million. The percentages use the unrounded totals. A zero would mean no qualifying records or no share of estimated cost. A missing estimate would be unknown. Negative shares do not apply. These data cannot establish actual spending, economic loss, project viability, cancellation or a national rate for all proposals.

I checked column A and column W, rows 2 to 475 of both 2025 active workbooks, on the sheets `MPI 2025 Data` and `Données IGP 2025`. All 474 IDs are unique and all their costs match between editions. I compared the totals with the six `all,Canada` rows in `data/inputs/national/mpistock.csv` and every cut in `data/charts/01-inventory.csv`. The English workbook's notes in A4, A12, A19 and A25 of `About + Caveats` qualify coverage, nominal costs and revisions. The files stay local.

## 2. Recorded positions

Each count represents files with at least one qualifying action for a group in the 17 original Canadian case files chosen for study. The window runs from 4 November 2015 through 16 December 2026. This is a purposive selection of Canadian and cross-border cases. No adjustment for population, value or frequency applies.

| Group | Action records | Opposition | Objection | Either | Support | Conditional support | Either form of support | Both directions |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Indigenous | 126 | 10 | 13 | 15 | 6 | 5 | 8 | 8 |
| Environmental | 51 | 12 | 10 | 15 | 0 | 0 | 0 | 0 |
| Labour | 27 | 3 | 1 | 4 | 5 | 0 | 5 | 1 |

Eight files have both directions among Indigenous participants. The same file may have different participants and dates. Labour groups appear on both sides in Energy East, with one objection in April 2016 and four actions supporting it in July. Those five records count once on each side. Objections can address a condition or a right without opposing the project. The broader adverse count combines opposition and objections. Across all three groups, 17 files have at least one such record, 15 have outright opposition and 10 have some form of support. Mixed, neutral and unknown positions do not qualify on their own. A zero means no matching record was identified. Missing evidence cannot establish absence of a view. Negative counts are impossible. These figures give no group consensus, success rate, causal effect, loss or population prevalence.

I selected `selection=lead` in `data/design/families.csv` and checked the dated records directly in the six collections under `data/records/*/actions.csv` against `results/cases/actions.csv`. Of 379 rows, 350 concern leads, 239 fall inside the window and 35 of those are in the other group. The remaining 204 rows yield the file sets above. Their counts and the complete ID lists agree with `data/charts/02-positions.csv`. The pilot companion, draws, reserve and other additional cases are outside the 17. Energy East examples include D232 to D238.

## 3. Time to an initial ruling

The median number of calendar days from first indexed notice of application to issue of the initial ruling differs by 188 days between the two groups. Among rulings with an application notice and a hearing notice the difference is 10.5 days. The comparison uses the same start and end events in both samples.

| Sample | Organized adverse request recorded | None identified in the written reasons | Difference in medians |
| --- | --- | --- | --- |
| Application notice found | 322 days in 21 of 24 | 134 days in 23 of 26 | 188 days |
| Both notice types found | 322.5 days in 20 of those 21 | 312 days in 5 of those 23 | 10.5 days |

These are initial Alberta Utilities Commission decisions on new wind and solar facilities issued during 2023 to 2025. Application notices span 11 April 2022 to 14 May 2025. A request includes organized efforts to obtain refusal, relocation, material conditions or another adverse change. The definition includes local groups, municipalities and firms. The comparison group could have objections outside the recorded reasons. No population, price or calendar pause adjustment applies. A hearing notice alone cannot establish a hearing took place.

Of 51 initial rulings, six lack an indexed application notice. They are 27486, 27652 and 28847 with requests, and 28828, 29048 and 29668 without an identified request. File 29156 has an unclear request and a 91-day interval. It stays out of both groups. The 25 cases with both notices form a subset of the 44 with classified requests and application notices. The smaller group loses one and 18 cases respectively. A missing date gives no interval. Zero would mean issue on the same day. A negative interval would warrant rechecking dates. A negative difference between medians would mean a shorter interval for recorded requests. Neither comparison estimates added delay, the effect of holding hearings or time from filing the original application. Selection, case complexity, revisions and the approvals pause can affect the comparison.

I matched 309 wind, solar or photovoltaic decision report titles from the two raw AUC decision indexes to `data/inputs/auc/titles.csv`. I used the 51 initial dispositions and the adjudicated organized request classification in `results/auc/adjudication.csv`. The raw `AUCn` notice index gives the earliest dates by proceeding. I checked the dates, notice counts and intervals in all 51 rows in `results/auc/notice-sequence.csv` and the four results in `data/charts/03-time.csv`. Files 27589 and 29082 give the first pair of medians. For the subset, 27589 spans 31 August 2022 to 19 July 2023, or 322 days. File 28325 spans 31 July 2023 to 18 June 2024, or 323 days. Their midpoint is 322.5 days. File 28587 gives the other median of 312 days. Hearing notice 29372-F0047 has a printed year of 2024 against an indexed year of 2025. The calculation uses its existence and the application and ruling dates. Dropping the file gives 323 against 312 days in the subset.

## 4. Grassy Mountain tax and royalty forecasts

Benga's March 2020 filing for its proposed Grassy Mountain coal mine in Alberta projected very different annual revenues for three long-term metallurgical coal prices. The reference case uses US$140 per tonne. The model covers 23 operating years. The source table separates annual averages in millions of real 2019 Canadian dollars from net present values discounted at 8%.

| Coal price in US dollars per tonne | Alberta tax | Federal tax | Alberta royalty | Annual total in 2019 dollars | Annual total in 2025 dollars | Separate 2019 net present value |
| --- | --- | --- | --- | --- | --- | --- |
| 100 | 6 | 10 | 3 | 19 | 22.9 | 108 |
| 140 | 19 | 28 | 30 | 77 | 93.0 | 503 |
| 200 | 38 | 57 | 65 | 160 | 193.2 | 1,137 |

All monetary entries after the coal price are CAD millions. At US$140 a tonne the annual sum is $19 million plus $28 million plus $30 million. The $77 million average is $93.0 million in 2025 purchasing power after multiplying by 164.2 divided by 136.0. The real 2019 average is $58 million above the low case and $83 million below the high case. Municipal taxes are separate. The scenarios are alternatives, so they cannot be added. A zero annual average would mean no net modeled payment for that item over the operating period. Individual years may have no royalties despite a positive average. No negative forecast or missing amount is plotted. A gap would leave an amount unknown.

Benga's model does not establish receipts, GDP, profit, net public benefit or economic loss attributed to a decision or an actor. The 2021 Joint Review Panel judged the royalties likely overstated and lacked confidence in the tax estimates. Benga's original Table 6.3-1, printed page 15 of Addendum 11, PDF page 24, resolves the conflicting net present value wording in paragraph 2846 of the panel report. Paragraphs 2798, 2819 and 3043 identify the price basis, caveat and operating horizon. I checked K070 to K076 against the rendered filing and the separate annual and discounted entries in `data/records/K/measures.csv`. I used Statistics Canada table 18-10-0005-01, Canada all-items CPI vector v41693271, 2002 = 100, from the original 18100005 archive. Both CPI observations match `data/inputs/national/prices.csv`. Each amount in `data/charts/04-coal.csv` agrees with the calculation.

## Verification method

The source rows support every numeric cell checked. I used Python 3.12, direct workbook XML, CSV and JSON, decimal arithmetic, calendar subtraction, sorted medians and Poppler to check the local editions against the repository inputs and chart data independently of the build. Input hashes for the raw inventory, CPI, AUC indexes, filing and panel report match their registers. The goal was to verify calculations and interpretation for Canadian readers. This review accepts the underlying adjudication and action classifications as inputs. It does not recode the cases or establish that searches were exhaustive.
