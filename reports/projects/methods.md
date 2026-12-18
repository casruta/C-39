# How to check the comparisons

The [article](README.md) draws on the Canadian major projects research pilot, edition of 17 December 2026, revision `e6bc451`. The [printable brief](brief.pdf) covers the wider study. The observation window ran from 4 November 2015 through 16 December 2026. Each record ends at its last verified event. I included earlier proposals with decisions in that period.

## Who did what

The [file guide](guide.md) walks through one case from proposal to tribunal order. The [17 outcomes](data/outcomes.csv) give one row per project. Each row identifies selected participants, the authority or operator, a dated event and links to source identifiers. The last three columns give the physical plan, intervention and documented result in the article’s words. The dates in the table refer to the events described in the event column. Some accounts include events before the observation window to explain the sequence. For example, the Coastal GasLink date marks the start of commercial tolls. It does not date the first gas flow.

I classified a proposal by the step that stopped that version. A federal direction and the resulting dismissal count together. Developers withdrew three proposals during review and cancelled two projects later. I counted Keystone XL as a cancellation during construction because TC Energy ended the project after it lost the border permit. Northern Pulp was an existing operation. The two operating pipelines and that mill account for the difference between 17 projects and 14 stopped proposals.

The `stage` column records the outcome and the stage of review, construction or operation when it occurred. I used the decisive authorization and the documented construction history. I counted Northern Gateway with the three overturned approvals because the court removed the original approval before Cabinet chose rejection. I counted Keystone XL as partly built because the [Canada Energy Regulator](https://www.cer-rec.gc.ca/en/about/news-room/whats-new/2021/cer-continues-oversight-role-kxl.html) recorded about 150 km of pipe installed in Canada by the end of 2020. That distance predates the January suspension. The stage labels do not measure site preparation, spending or the share of work complete.

For the six mine plans I counted the five entries in the mining sector, including the Mary River expansion, and the Frontier oil sands mine. The three pipeline proposals include Energy East, which would have combined existing and new pipe. The Clyde River survey was the only exploration proposal.

The [reviewed decisions](data/rulings-reviewed.csv) answer a separate question about which requests succeeded. Use `event_id` to join the [requests](data/participants.csv) to the decisions and `project_id` to join both to the outcomes. Each row in the decisions file gives the ruling, its limits and its source identifiers. A group can succeed at a hearing and see the project go ahead.

## Where the figures come from

[Project names and selection](data/projects.csv) identify the 17 original projects as `lead`. The other ten comprise a companion case, four registry draws, a reserve and four additional comparisons. They illustrate alternative explanations, including changes in market conditions. The 27 files have different histories and selection rules. They cannot supply the denominator for a national cancellation rate.

The [source index](data/sources.csv) contains links, dates, page or paragraph references and SHA-256 checksums of the editions used for the selected case records. Match each identifier in a `sources` column to `source_id`. A vertical bar separates multiple references. Several passages can come from one document. The article uses the original Python chart of participant positions. The Alberta timing chart remains available in the research files. Their numerical inputs are [waiting times](data/time.csv) and [recorded positions](data/positions.csv).

## Alberta

The commission’s decision index yielded 309 reports with matching title terms among 1,020 decision reports issued in 2023–25. Screening for initial rulings on generation left 51. I counted combined proceedings once, excluded later amendments and treated conditions on a full approval separately from approval of only part of a plant. A check using other titles uncovered additional decisions. I kept the original screen fixed.

Join the [initial rulings](data/rulings.csv) and [notice dates](data/notices.csv) by `initial_file`. Use the [document index](data/documents.csv) to locate notices by proceeding. The `organized` field includes associations, municipalities and people acting together. The narrower `target` field covers Indigenous, environmental and labour organizations. A request for a substantive change qualifies. Participation alone does not.

| Recorded organized objection | Initial rulings | Dated application notice | Both notices | Refusals among all rulings |
| --- | ---: | ---: | ---: | ---: |
| Yes | 24 | 21 | 20 | 4 |
| None found | 26 | 23 | 5 | 3 |
| Unclear | 1 | 1 | 0 | 0 |

For each row with a known classification, subtract the application notice date from the date of the initial ruling. Calendar time includes pauses. In the second comparison keep the same start date and require a hearing notice. A notice does not establish that a hearing took place. The comparison group shrinks to five. Replacing one file could move the middle observation considerably.

The [Airport City Solar orders](data/costs.csv) give the association $55,151.35 in December 2023 and the $31,290.04 balance in April 2024. Use only the two rows for the Métis association. The other rows concern a separate local group. The total of $86,441.39 represents an award, with no assumption about when it was paid.

## Participation and decisions

The [position records](data/actions.csv) give the participant, request, date and stance for 210 actions involving the three groups in the 17 selected projects during the period, including US proceedings involving Keystone XL. Count each project once per group for opposition or objection and once for support or conditional support. Mixed and unknown positions stay separate. The date can identify the record that documents a position. The [institutional support check](data/support.csv) also considers who spoke, whether accounts conflict and whether the endorsement covered the development itself. Equity partners are included in the main count. A classification of an Indigenous government’s position says nothing about the scope of its jurisdiction or treaty rights.

The [paired review](data/reviews.csv) covers 68 important or disputed actions, including earlier actions. They came from 16 of the 17 projects and three additional cases in the wider study of 27 files. Each received a first rating and a second rating from one of two AI reviewers who did not see the first rating. They shared selected evidence and definitions. A further review resolved 13 disagreements. The agreement count measures consistency on this selection.

The [participants](data/participants.csv) table links requests to decisions by `event_id`. A direct rating requires relief or a documented commitment that determined the result. A substantial rating requires explicit reliance on evidence or a material argument. Count a shared order once even if several parties secured relief on different grounds.

| Successive restrictions | Actions | Decisions | Projects |
| --- | ---: | ---: | ---: |
| Direct or substantial, decision within period | 27 | 20 | 13 |
| Also require opposition or objection | 24 | 17 | 12 |
| Also require the action within period | 19 | 15 | 11 |
| Also require a Canadian authority or sponsor and a clear remedy | 16 | 12 | 10 |
| Also verify initial Canadian capital cost above $100 million | 2 | 1 | 1 |

The [sensitivity table](data/decisions.csv) shows the effect of alternative restrictions. The last row tests whether I could verify the first budget for the original design. For example, Kincardine had a later estimate of about $1 billion, but the original budget remains uncertain. Missing budgets can exclude large projects. A decision can change the process without determining the investment outcome.

## Northern Gateway

The [2012 sponsor study](https://apps.cer-rec.gc.ca/REGDOCS/File/Download/832978#page=88) reports alternative scenarios in Table 5.1 and Appendix C. The [scenario table](data/gateway.csv) expresses each net present value in millions of 2012 Canadian dollars. At 8%, the assumed price gain adds $17,851 million to producer benefits and $9,367 million to taxes and royalties, while raising refiners’ costs by $3,476 million. The difference of $23,742 million reconciles the two forecasts. These alternatives concern one investment. They cannot be added to Enbridge’s impairment or attributed to a particular participant.

## Bill C-39

Parliament records royal assent on 16 December 2026 for the [Building Canada Strong Act](https://www.parl.ca/legisinfo/en/bill/45-1/c-39) ([Loi visant à bâtir un Canada fort](https://www.parl.ca/legisinfo/fr/projet-de-loi/45-1/c-39)), S.C. 2026, c. 36. The separate assent print was unavailable when checked on 17 December. I used the text passed by the House in [English](https://www.parl.ca/DocumentViewer/en/45-1/bill/C-39/third-reading) and [French](https://www.parl.ca/DocumentViewer/fr/45-1/projet-loi/C-39/troisieme-lecture). The Senate committee reported the bill without amendment. The dates below describe a hypothetical application under those provisions.

- **Clauses 119 and 128.** The measure is the length of new right of way. Land alongside and contiguous to certain existing corridors is excluded. The Commission has 60 days to check completeness. For a pipeline certificate application requiring less than 300 km of new right of way, the Commission has up to 300 days from a complete application to publish its decision in a report and then acts on that decision under section 184. At 300 km or more, it has up to 180 days to send its report to the minister. Cabinet then directs approval or dismissal under section 186.1. Both report periods allow exclusions and an extension of up to 90 days for required Indigenous consultation.
- **Clauses 155 and 158.** An order sets the commencement date for the energy amendments. Applications already deemed complete under Parts 3 or 4 stay under the previous rules. I assume no particular commencement date or retroactive application.
- **Trans Mountain.** The [Cabinet record](https://gazette.gc.ca/rp-pr/p1/2019/2019-06-22/html/sup1-eng.html) dates the reconsideration order to 20 September 2018 and the report to 22 February 2019, 155 calendar days later. Consultation resumed on 5 October 2018. Cabinet directed approval on 18 June 2019. The reconsideration followed a court judgment, so the new initial report deadlines cannot be subtracted from that interval. The one-month example tests a hypothetical earlier report while holding consultation needs fixed.

## Verification

Run `python3 reports/projects/check.py` from the blog root using the Python standard library. The check reconstructs the stage and sector counts, medians from dates, refusal counts, position overlaps, review counts, awards and forecast comparisons. The underlying pilot separately checked original documents and calculations. I used its audited extracts because the question concerns specific dated decisions. A regression on these selected files would leave project complexity, missing applications and unequal follow-up unresolved.

The [editorial review](review/reading.md) records the updated checks. A separate reader checked the distinction between securing a hearing, overturning an approval and ending a project. The chart was inspected at full size and 375 pixels. The blog’s tests check both language editions, citations and feeds. The checks do not constitute independent human legal or economic review.
