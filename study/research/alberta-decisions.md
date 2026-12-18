# What happened when organizations asked Alberta to change a power project?

**Recorded organized objections went with more partial approvals and longer median review times. The refusal comparison changes direction by year.** A rural municipality, a local landowner group and a First Nation can ask very different things. Only three of the 51 rulings clearly record an adverse request by one of the three types of participant central to this study. The wider comparison tests what the reasons say about organized participation of any kind.

## How the study found the rulings

[The screen](../protocol/auc.md) fixed the English title terms wind, solar and photovoltaic before coding outcomes. The December 2026 extract of the Alberta Utilities Commission Decisions index contained 5,000 entries. Of 3,141 entries dated 2023–25, 1,020 were decision reports. The terms identified 309 reports. After the initial 60 candidates a second reading brought five more to full review. Three of the five covered initial generation decisions. The remaining 244 exclusions relied on titles. The [independent notes](../review/auc-independent/screening-notes.md), [screen](../data/inputs/auc/titles.csv) and [document list](../data/inputs/auc/documents.csv) preserve the steps.

We retained 51 initial rulings, including combined proceedings. One decision can dispose of several applications. We counted the result on the generation proposal separately from ancillary connections. A partial result includes approval of only part of the proposed generation design. Conditions alone do not create a partial result. Decisions on later review, amendments, costs and transfers sit outside this denominator. We joined separate orders and reasons, including Rising Sun, using the original issuance date. The [rulings table](../results/auc/rulings.csv) gives a document URL, request and outcome locators, MW, dates and matching status.

The title screen misses some projects. An [independent check](../review/verification/auc-title-check.csv) located four additional rulings through other titles or cross-references. These include two plants just under 5 MW and a refusal on a preliminary issue at Coaldale. They establish a direction for further searching. Adding this selected handful would still leave an unknown discovery rate. We preserved the fixed set.

## What the decisions say

| Recorded organized request | Initial rulings | Approval | Partial | Refusal | Refusal rate |
| --- | ---: | ---: | ---: | ---: | ---: |
| Present | 24 | 17 | 3 | 4 | 16.67% |
| None identified | 26 | 23 | 0 | 3 | 11.54% |
| Unclear | 1 | 1 | 0 | 0 | — |

The request must seek refusal, a change of location, a substantive condition or comparable change. It may be from an organization, government, named group or people acting together. The absence category can include individual, withdrawn or resolved concerns. At Winnifred the reasons did not identify what an unsuccessful applicant for standing sought. The dash omits a rate for that one case. These are classifications of published reasons. A short uncontested decision may record less history.

The [first reader](../review/auc-first.csv) and [independent reader](../review/auc-independent/sealed.csv) agreed on all dispositions, 50 of 51 organized-request classifications and 47 of 51 classifications for the three target groups. [Cohen’s kappa](../results/auc/agreement.csv), which subtracts agreement expected from the observed category frequencies, was 0.961 for organized requests and 0.523 for the rarer target groups. One disputed association member can change that small total materially. [Resolutions](../review/auc-rulings.csv) retain the evidentiary basis for each change. Read the recorded position and the actual relief separately.

### How stable is the comparison?

Four refusals out of 24 less three out of 26 equal 5.13 percentage points. Counting partial decisions with refusals increases that gap to 17.63 points. The files with requests recorded 14 design revisions, compared with six among the 26 others. These include changes unrelated to any intervenor. Other revisions concern assessments, corrections and commitments. A revision recorded in the reasons can precede the request.

| Subset | Refusals with a request | Refusals with none identified | Difference in percentage points |
| --- | ---: | ---: | ---: |
| 2023 | 1/5 | 1/7 | +5.71 |
| 2024 | 0/10 | 2/12 | −16.67 |
| 2025 | 3/9 | 0/7 | +33.33 |
| 2023 and 2024 | 1/15 | 3/19 | −9.12 |
| Below 100 MW | 1/8 | 2/18 | +1.39 |
| At least 100 MW | 3/16 | 1/8 | +6.25 |
| Same design and registry cost above C$100 million at entry | 0/3 | 1/3 | −33.33 |

The [subsets overlap](../results/auc/splits.csv). Omitting 2025 reverses the comparison. The [year and capacity results](../results/auc/differences.csv) use the underlying fractions before rounding. The issue-year flow was 12, 23 and 16 rulings. The harness’s [two-endpoint check](../claims.json) compares 12 with 16. The intervening peak precludes reading that change as steady growth. The study does not treat a year of issuance as a proposal year.

[Dropping one decision at a time](../results/auc/one-ruling-sensitivity.csv) gives gaps from +1.51 to +8.67 points. Omitting four borderline classifications together leaves 3/20 against 3/26, a difference of 3.46 points. Dropping a further decision can reverse that sign. The borderline files involve an expert recommendation, a joint household, a supportive municipality seeking terms and compliance requests at Sollair. The [full set of tests](../results/auc/outcomes.csv) separates any concern, identifiable target groups, unresolved cases, exact designs and related versions. Related proposals can have different owners or capacities. We did not substitute generating capacity for capital.

### Three target-group files

- **[Foothills Solar](https://prd-api-efiling20.auc.ab.ca/Anonymous/DownloadPublicDocumentAsync/786809).** The Alberta Wilderness Association participated through the Frank Lake group. Cold Lake First Nations supported the project. The Commission refused the proposed 150 MW plant. Read paragraphs 9, 53–54, 69–70 and 86 for the parties and the role of evidence on bird risk. The province also supplied relevant evidence.
- **[Airport City Solar](https://prd-api-efiling20.auc.ab.ca/Anonymous/DownloadPublicDocumentAsync/803914).** The Commission approved 112 MW. Paragraphs 189–190 expressly connect a 30-metre permanent watercourse setback and opportunities to comment on weed and reclamation plans to the Lac Ste. Anne Métis Community Association’s concerns. In paragraph 118 the panel declined to require the wider role in reclamation planning that the association sought. That is documented influence on design and implementation even though the refusal request failed.
- **[Fox Meadows Wind](https://prd-api-efiling20.auc.ab.ca/Anonymous/DownloadPublicDocumentAsync/837930).** The Edgerton Land Advocates group requested refusal or conditions. Appendix A lists the Alberta Wilderness Association. The Commission excluded the proposed T24 location. Municipal setback and residential impacts matter to this partial result. Neither coalition appearance establishes that the association alone changed a ruling.

Two coalition appearances make the Alberta Wilderness Association a repeated participant in this small set. Only Airport City remains if membership alone cannot qualify a participant. The 1/3 versus 6/46 refusal comparison for all target groups has two unresolved observations. Dropping any one file gives a difference ranging from −13.04 to +36.96 percentage points. It cannot establish comparative effectiveness.

### Which clock?

[Notices](../results/auc/notice-sequence.csv) are public process dates. We subtracted the notice date from the first ruling date in calendar days, without adding one. Medians give each ruling equal weight. The midpoints of two central values can include half a day.

| Interval and restriction | With request, files | Median days | None found, files | Median days |
| --- | ---: | ---: | ---: | ---: |
| Application notice to ruling | 21 | 322 | 23 | 134 |
| Same clock, dated PDF confirmation | 19 | 323 | 23 | 134 |
| Same clock, no overlap with approval pause | 10 | 294 | 18 | 113.5 |
| Same clock, both notice types | 20 | 322.5 | 5 | 312 |
| First hearing notice to ruling | 23 | 243 | 5 | 230 |
| Exact application, filing or registration day to ruling | 6 | 568 | 8 | 132.5 |

The [two timing tables](../results/auc/calendar-days.csv) and [notice splits](../results/auc/notice-splits.csv) preserve other subsets. Forty-five files have an application notice, including the one unclear request. Three additional files have a hearing notice only. Some moved straight to a hearing notice. The remaining three lack either identified notice. A public notice need not mark the date the application became complete. Only 14 rulings supply a precise application, registration or filing date. The [date log](../sources/auc/process.csv) retains the distinctions.

A hearing notice appears in 23/24 request files versus 5/26 comparison files. A hearing can result from the request, a complex site or other issues. Conditioning on it can therefore hide a mechanism of interest or select unlike cases. The two groups with both notices already differed before the hearing notice. Their median intervals to that notice were 75 and 69 days. Medians for successive stages need not sum to the median of the whole. One hearing notice has a [conflicting printed year](../sources/auc/date-review.csv) on file 29372. Excluding it leaves 323 days versus 312 among cases with both notices. The approval-pause check excludes intervals overlapping 3 August 2023 through 29 February 2024. It does not assume work ceased during every day of that interval.

## A first ruling can change

Rising Sun’s initial refusal became an approval after changed circumstances. Fifteen Willow Ridge locations were disallowed on review. Proteus 2 returned with a 100 MW proposal after refusal of the 164 MW component. A new filing for Eastervale establishes registration only. The [17 linked follow-ups](../sources/auc/later.csv) include costs and later orders through 2026. A later decision is not substituted into the original outcome.

## Money actually ordered

The Commission ordered **C$4,922,079.32 in net principal across 24 associated files**, including C$84,363.59 on four later reviews. The [51 entries](../data/inputs/auc/orders.csv) derive from 31 documents, distinct from the 51 initial rulings. The median per covered file was C$205,255.22. The other 27 files have no amount in this ledger. They cannot be assigned zero participation costs. The [independent audit](../review/verification/awards.md) recovered two omitted orders and checked interim balances, a refund and changed payment terms.

At Airport City the Métis association’s C$55,151.35 interim award plus C$31,290.04 balance equals C$86,441.39. That is part of the [file total](../results/auc/awards-by-file.csv). Counting the full final entitlement again would duplicate the interim award. Two group awards involved rosters that included the Alberta Wilderness Association. The amounts cannot be allocated to that member. At Caroline later reasons confirm payment with interest and a separate order requires a C$100 refund plus applicable interest. Only principal enters the calculation.

A cost award is a reimbursement obligation. It does not measure campaign contributions, internal time, the net resource cost to Canada or the delay caused by any party. The [payee breakdown](../results/auc/awards-by-beneficiary.csv) preserves joint awards and confirmed orders without adding private payments of undisclosed size.
