# Independent registry check

On 17 December 2026, I recalculated the figures from 212 originals. All 10,029 checked cells across 30 tables agree at the stored precision. This verifies registry arithmetic. It cannot establish commercial outcomes, causation or economic losses.

## Alberta

The [history](https://majorprojects.alberta.ca/api/ProjectHistory) has 113,006 keyed rows out of 141,647. Keys cover every month from January 2017 through November 2026. The [11-year feed](https://majorprojects.alberta.ca/api/MajorProjects?years=11) omits 110 historical IDs and adds eight, two labelled cancelled. All 3,383 shorter-feed stages agree.

Of 1,301 broad-sector proposals first seen from 2017, 483 lacked initial costs, 12 equalled $100 million and 186 exceeded it. Last costs yield 201. Restricting entry to 2017–25 gives 175 nominally, 199 using CPI and 206 using the investment price index. Listing year approximates estimate year.

Recorded exits require continuous histories, matching stages and a log in the last observed month or the next. Conditional rows remove known exits through month 12.

| Months from listing | Calendar eligible | Early exits removed | Denominator | Cancelled | Completed | No terminal label | Unresolved | Cancellation bounds |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 0–36 | 134 | 0 | 134 | 6 | 25 | 100 | 3 | 4.5–6.7% |
| 12–36 | 134 | 2 | 132 | 5 | 24 | 100 | 3 | 3.8–6.1% |
| 12–48 | 123 | 1 | 122 | 11 | 32 | 76 | 3 | 9.0–11.5% |

Only the last row spans 36 months after the landmark. Its bounds treat unresolved records as potentially at risk. Treating IDs 10578, 4272 and 10968 as unresolved widens them to 7.4–12.3%. I checked all timing, cohort, sector and threshold splits.

- IDs 1985 and 3479 lack current links. [4423](https://majorprojects.alberta.ca/details/Lathom-Solar-Project) logs cancellation in November 2023, disappears for three months and reappears through December 2025. ID 12183 has a July 2026 entry-stage conflict outside these clocks.
- Alberta’s [definitions](https://majorprojects.alberta.ca/methodology) require proponent confirmation of cancellation and allow completion before opening. The pages for [4411](https://majorprojects.alberta.ca/details/Elan-Hard-Coking-Coal-Project) and [3646](https://majorprojects.alberta.ca/details/Aurora-Sun-Cannabis-Production-Facility) describe a hold and partial completion plans respectively. Both carry cancellation labels.

## National inventory

All nine 2016–24 count balances close. The 2017–20 updates record 94 suspensions or cancellations. The 2021–24 updates explicitly include holds and record 144 interruptions. Records can re-enter. The [2024 update](https://natural-resources.canada.ca/science-data/data-analysis/natural-resources-major-projects-planned-under-construction-2024-2034) splits Figure 1’s 98 inactive records into 49 interruptions and 49 verification removals. The [2021 summary](https://natural-resources.canada.ca/sites/nrcan/files/emmc/pdf/EN_version-2021_MPI_Report.pdf) uses $589 billion for 2020. Table 1 note 3 revises this to $616 billion.

The 2025 active workbooks agree on all checked fields across 474 IDs totalling $636.589 billion. The 359 above $100 million total $630.226 billion. Twelve equal the cutoff. The publisher’s `About + Caveats` sheet flags regional differences in inactive status (A16), exclusion of uncosted projects (A19), incomplete assessment coverage (A22) and revisions (A25).

One subtotal depends on precision. For In Review above $100 million, raw XML decimals yield $133.555 billion. Rounding the total first to the stored nine decimals in millions yields $133.556 billion.

The [national map archive](https://ftp.maps.canada.ca/pub/nrcan_rncan/Natural-resources_Ressources-naturelles/major_projects_inventory/major_projects_inventory.shp.zip) contains 295 points and 23 lines. All 318 costs agree within $0.005 million and give identical threshold classifications. Among 156 absent workbook IDs, column S labels 44 Point, eight Line and 104 blank.

## Federal assessments and British Columbia

English, French and alternate queries agree on 6,600 assessment IDs. Of 348 terminated assessments, 55 started before the study, 267 in the Trudeau period and 26 in the Carney period. Of the 267, 74 have Carney-period updates. Updates cannot date terminations. [Assessment 21799](https://www.iaac-aeic.gc.ca/050/evaluations/proj/21799?culture=en-CA) illustrates why assessment completion cannot establish project completion.

All 648 B.C. records show 1 December 2024 as their last update. Of 200 above $100 million, 32 have the involvement indicator and 15 have agreement-field text. Record 4021 mentions traditional territory alone. The field cannot establish an agreement or a community’s position.

## Reproduce the check

From the repository root run `python -B analysis/audit_registries.py --raw path/to/originals`. Tested offline with Python 3.12.14 and Poppler 25.03.0. The check detected an altered value, missing and duplicate keys, and an incorrect SHA-256 sidecar. Review any change to the combined source fingerprint.

- For `N2016.pdf` through `N2023.pdf`, the PDF pages are 7, 8, 8, 8, 6, 6, 7 and 6 respectively. I checked Poppler’s layout text against rendered pages. The 2021–23 summaries supply dollar values. The 2024 source is `N2024.html`, lines 247–258.
- For `MPI_2025_Active_Projects`, check `MPI 2025 Data` and `Données IGP 2025`, rows 2–475, columns A, E, S–Y and AC. I multiplied amounts by the 2025 index divided by the observation year’s index using Statistics Canada series v41693271 (CPI) or v62471008 (gross fixed capital formation).
- I checked `IA`, `IFr` and `IAlt` layers 0–2, `BCwfs.json`, Alberta history, 10- and 11-year feeds and 184 timestamped logs. Slots 9–12 reproduce 11, 42, 160 and 37 ordered candidates. Slot 9 includes 11901 already under construction and 11760 in the transition month. Eligibility needs separate review.
