# Independent answer key for the four charts

I prepared this key from the source records, study definitions and chart CSVs before seeing any reader response, project report, chart image, chart caption or alt text. The numbered items correspond to the six reader questions. The examples are interchangeable with any accurate reading of another entry. The supporting checks distinguish details in the data from what a reader can reasonably be expected to recover from a figure. A reader can flag an omitted detail. The wording question calls for the reader’s own judgement.

## 01. Active resource inventory

1. A small share of the records accounts for much of the potential capital cost. Raising the cost threshold removes a larger share of records than of estimated dollars.
2. Natural Resources Canada’s 2025 inventory covers 474 active records in Canada, including 318 in energy, 132 in mining and 24 in forestry. The snapshot covers construction under way and projects planned for the 2025–35 horizon. It includes older proposals. It is a single inventory edition.
3. The cut-offs use the inventory’s current estimates of potential capital cost in nominal Canadian dollars, with no inflation adjustment. Each percentage uses the entire inventory as its base. The two bases are 474 records and about C$636.589 billion. There is no population adjustment.
4. Each row selects costs **strictly above** that threshold. Values equal to it fall outside that row. The rows overlap. Compare each share of records with the share of dollars at the same cut-off. A zero share would mean none above the cut-off, subject to rounding. A negative share is impossible here. A difference between shares is in percentage points. A missing value would be unavailable.
5. The 25 records above C$5 billion made up 5.3% of all 474 records and 54.3% of potential capital cost, or approximately C$345.414 billion.
6. The estimates do not establish how much was spent, lost, cancelled or caused by any participant. The inventory cannot establish totals for all Canadian development or identify every newly announced proposal. “Active” includes planning, review, approval and construction.

| Strict cut-off in C$ | Above | Equal and excluded | Record share | Above in C$ billions | Capital share |
| --- | ---: | ---: | ---: | ---: | ---: |
| 100 million | 359 | 12 | 75.7% | 630.226 | 99.0% |
| 250 million | 262 | 4 | 55.3% | 614.015 | 96.5% |
| 500 million | 185 | 5 | 39.0% | 585.272 | 91.9% |
| 1 billion | 106 | 8 | 22.4% | 526.681 | 82.7% |
| 5 billion | 25 | 2 | 5.3% | 345.414 | 54.3% |

I recomputed the thresholds from column W of both NRCan active workbooks using each published project ID once. The publisher’s 2025–35 summary and the workbook notes give the coverage and price basis.

## 02. Documented positions

1. The same project file can contain objections and support from people or bodies in the same broad category. Indigenous participants and environmental groups each have objections or opposition in 15 files. Labour has such records in four. Support including conditional support appears in eight, zero and seven files respectively.
2. The denominator is the same 17 original, deliberately selected project files with Canadian connections for every category. Actions qualify from **November 4, 2015 through December 16, 2026**, inclusive. These files can concern older projects. They include Canadian and US participants and proceedings. For example, Keystone XL includes US tribal plaintiffs, environmental litigation in US courts and union activity in Nebraska. The categories describe participants, including rights holders and individual representatives. They do not imply that everyone acted for an entire community or in Canada.
3. Count a file once within each category and direction, regardless of how many actions it contains. One direction combines outright opposition with objections, including requests for changes or reconsideration. The other combines support with conditional support. Mixed, unknown and neutral records alone qualify for neither. The three categories contain 126, 51 and 33 in-period rows respectively, or 210 in total. The plotted file counts are distinct from counts of rows, organizations, votes or people. No price or population adjustment applies.
4. Compare categories within each direction and directions within each category against the same 17 files. Directions and categories overlap and cannot be added to give a unique total. Zero environmental support means no supporting record was located under this coding. Uneven coverage or a gap gives no proof of silence, opposition or consent. Negative counts are impossible. A difference in counts measures documentation only.
5. Of the 17 files, seven had labour support including conditional support and four had a labour objection or opposition. Energy East and Énergie Saguenay each counted in both directions, so nine distinct files had at least one of these two labour positions.
6. These purposively chosen files cannot support a national prevalence estimate, a claim that an entire group held one view or a conclusion about which intervention caused delay, refusal, cancellation or loss. An objection can challenge a particular permit or ask for a change without opposing the entire project. Different parties, stages or dates can account for the overlap.

| Participant category | Opposition | Objection | Either | Support code | Conditional support code | Either kind of support | Both directions |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Indigenous | 10 | 13 | 15 | 6 | 5 | 8 | 8 |
| Environmental | 12 | 10 | 15 | 0 | 0 | 0 | 0 |
| Labour | 3 | 1 | 4 | 7 | 1 | 7 | 2 |

I filtered the files marked `lead` in `data/design/families.csv` and applied the study dates to `results/cases/actions.csv`. The earliest and latest dated records in these three categories are November 9, 2015 and October 14, 2026. Those observations lie inside the study window. Across all three categories, 17 distinct files contain an objection or opposition and 11 contain some support. The labour support files are Energy East, Frontier, Grassy Mountain, Keystone XL, Mary River Phase 2, Northern Pulp and Énergie Saguenay. The labour objections or opposition are at Coastal GasLink, Energy East, Énergie Saguenay and Trans Mountain Expansion. The US examples are documented in D115–D118, D129–D131 and D146.

### Union evidence behind the counts

- The 2021 Joint Review Panel report on Grassy Mountain, PDF page 38, printed page 14, paragraph 88 (B813), describes an October 17, 2019 support letter from Ironworkers Union Local 725. The panel lists this group among those who did not participate in the hearing.
- Five October 2020 BAPE briefs provide support from four union bodies at Énergie Saguenay. FIPOE expressly conditions support on continuous monitoring of consultation, construction and operations (DM451, R002, pages 8 and 11). Local 271 supports construction (DM1496, R003, page 6). Local 791 and its regional representative support the project in two briefs (DM1961 and DM2090, R004 and R005, page 5 of each). The latter also asks for workforce planning.
- Local 144 expresses support and calls for mitigation (DM1984, R007, pages 2 and 18). Its reference to conditions on acceptance leaves unclear whether its own endorsement depends on them. The recorded support code does not prove an unconditional endorsement. Classifying this one as conditional would leave both labour file totals unchanged. The operator’s personal endorsement (DM1567, R006, page 2) establishes no union mandate and is outside the labour count.
- These six labour records raise the in-period labour record count from 27 to 33, the support file count from five to seven, and overlap from one to two. Énergie Saguenay already had a faculty union resolution opposing the project. A file with both kinds of support still counts once.

## 03. Time to a ruling

1. The median interval is longer where the written reasons identify an organized request for an adverse change. The observed gap is much smaller among files with both an application notice and a hearing notice.
2. The Alberta Utilities Commission issued 51 initial decisions on new wind and solar generation facilities in Alberta in 2023–25. The sample comes from the published decision index. Application notices for the measured cases date from 2022–25. A request can come from a municipality, local group or another organized participant seeking refusal, relocation, material conditions or another adverse change. The comparison extends beyond the three participant types in chart 02.
3. Measure **median elapsed calendar days from the application notice to issuance of the initial decision**. The clock includes any overlapping regulatory pause. The filing date and the hearing date are separate events. Of 24 rulings with a request and 26 with none identified in the reasons, 21 and 23 have a usable application notice, giving 44 measured rulings. One further ruling has unclear request status and falls outside both groups. The subset with both types of notice includes 20 and five measured rulings. The starting event stays the same.
4. Within each sample, compare the group with a documented request against those with none identified. The latter may still have faced opposition elsewhere. The differences in medians are 188 days and 10.5 days. Zero days would mean same-day notice and decision. A negative duration would indicate reversed dates. A negative difference would mean a shorter median with a request. Missing notice dates are excluded and never enter as zero.
5. Among the 25 rulings with both notice types and a clear classification, the 20 with an organized request had a median interval of 322.5 days, compared with 312 days for the five with no such request identified.
6. Neither difference estimates delay caused by objectors or by hearings. Hearings may reflect complexity or disagreement and can follow the requests. The smaller comparison group has only five rulings. Selection, case mix and timing prevent a causal interpretation.

| Sample | With request | No request identified | Difference in medians |
| --- | ---: | ---: | ---: |
| All usable application notices | 322 days (21 of 24) | 134 days (23 of 26) | 188 days |
| Both notice types | 322.5 days (20) | 312 days (5) | 10.5 days |

I matched the published AUC decision and notice indexes to the selected rulings and their adjudicated request codes. The single unclear ruling has a dated application notice. This gives 45 dated rulings before excluding that one. The year conflict for hearing notice 29372-F0047 does not change the application notice date. Omitting that file entirely would give a 323-day median for the remaining 19 requests in the smaller sample.

## 04. Grassy Mountain coal scenarios

1. Benga’s projected annual taxes and royalties rise sharply with the assumed metallurgical coal price. The joint review panel questioned these projections.
2. The figures concern Benga Mining’s proposed Grassy Mountain mine in Alberta, Canada. The company submitted the scenarios in March 2020 and the panel reviewed them in June 2021. The mine plan assumed 23 operating years. The scenarios are projections over an operating life and do not represent observations in three successive years.
3. Prices are US dollars per metric tonne of metallurgical coal. The original annual averages are millions of **constant 2019 Canadian dollars per year**, combining Alberta and federal income taxes with Alberta royalties. Municipal property taxes are separate. The CSV also gives purchasing-power equivalents in 2025 Canadian dollars and separate discounted present values. Those measures have different units or time bases.
4. Compare the US$100 and US$200 cases with the company’s US$140 per tonne reference. The low case is C$58 million below the reference per year and the high case is C$83 million above it, in 2019 dollars. A zero would mean no modelled payment for the measure in question. A negative difference from the reference would indicate a smaller projection. Missing amounts would be unknown. The scenarios supply neither probabilities nor an observed no-mine comparison.
5. At US$140 per tonne, Benga projected C$19 million of Alberta income tax, C$28 million of federal income tax and C$30 million of Alberta royalties per year, totalling C$77 million in 2019 dollars compared with C$19 million under the low-price assumption.
6. The figures cannot establish payments received or lost, GDP, economic benefit or the cost of any intervention. The panel found royalties likely overstated and lacked confidence in the tax estimates. “Annual average” does not promise equal payments each year. The separate discounted value represents a stream of payments.

| Coal price in US$/tonne | Alberta tax | Federal tax | Alberta royalty | Annual total | Annual total in 2025 dollars | Present value at 8% |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 100 | 6 | 10 | 3 | 19 | 22.9 | 108 |
| 140 | 19 | 28 | 30 | 77 | 93.0 | 503 |
| 200 | 38 | 57 | 65 | 160 | 193.2 | 1,137 |

All payment entries are C$ millions. Annual components and totals use 2019 dollars except for the stated 2025 column. The present values use 2019 dollars for the full stream. I separated the annual and discounted rows in Benga’s table 6.3-1 (PDF page 24, K070–K076). This resolves the conflict between the panel’s paragraph 2846 and the annual labels in its table 23-2. Paragraphs 2798, 2819 and 3043 clarify the units, reliability and operating period. The CPI conversion uses Statistics Canada’s Canada all-items annual index, vector v41693271, multiplying by 164.2 divided by 136.0.
