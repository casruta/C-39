# Bill C-39: Who’s standing in the way of Canadian projects?

## Introduction
<#!#>
An unexpected point of agreement between the Canadian right and left piqued my interest. I noticed voters on both the left and the right expressed great concern with giving Ottawa more control over which projects proceed (those that are aligned with Canadian national interests) and those which get cancelled and abandoned.

It was my initial assumption that most roadblocks were installed by unions and environmental groups, but this wasn't *exactly* the case. 

The main theme explored in this text relates to finding out which groups, people, government bodies, and stakeholders more broadly are responsible for stalling or out right cancelling projects of national interest - the key projects that enable us to remain independent and sovereign whilst being able to fund the groups that very often create said roadblocks in the first place. 

If there is one takeaway to think about after reading the article its this: should Canadians be more concerned with centralizing power in our elected federal government, when on the flip side, as it currently stands, this power remains in stakeholders we have no power to elect? 

</#!#>


## What happened to the 17 projects?

I examined 17 Canadian development projects that drew objections between November 2015 and December 2026. By December 2026, ministers, regulators, courts, a tribunal and developers had abandoned 14 key projects. Only two pipelines entered service and one operating pulp mill closed.

At Mary River in Nunavut, the proposal concerned around an expansion of an existing iron ore mine. Baffinland wanted a 110 km railway and a second dock at Milne Port. The company planned to ship up to 12 million tonnes of ore a year through the port. ([Nunavut Impact Review Board, 2022, p. 11](https://www.nirb.ca/portal/dms/script/dms_download.php?fileid=339558&applicationid=124701#page=50))

In 2022, Northern Affairs Minister Dan Vandal announced that he and his fellow ministers had turned down the expansion. They accepted the review board’s finding that Baffinland’s safeguards fell short, putting wildlife and Inuit food security at risk. Four years later, the Nunavut Impact Review Board still reported mining and crushing at Mary River.([Nunavut Impact Review Board, 2022, p. 252](https://www.nirb.ca/portal/dms/script/dms_download.php?fileid=339558&applicationid=124701#page=291) · [Dan Vandal, 2022, p. 1](https://www.nirb.ca/portal/dms/script/dms_download.php?fileid=342156&applicationid=124701#page=1) · [Nunavut Impact Review Board, 2026, p. 5](https://www.nirb.ca/portal/dms/script/dms_download.php?fileid=363595&applicationid=125767#page=6))

| Outcome | Count | Projects |
| --- | :---: | --- |
| Ministers, a cabinet or a regulator refused the proposal | 6 | Ajax, Morrison, Grassy Mountain, Kiggavik, Mary River Phase 2, Énergie Saguenay |
| A court or tribunal overturned approval and the project had no new approval by December 2026 | 3 | Ostrander Point, Clyde River, Northern Gateway |
| The developer withdrew or cancelled the project | 5 | Kincardine, Energy East, Frontier, Pacific NorthWest LNG, Keystone XL |
| The pipeline entered service | 2 | Trans Mountain expansion, Coastal GasLink |
| The existing mill closed | 1 | Northern Pulp |

[Project records and outcomes](data/clean/outcomes.csv) · [Who intervened and how](data/clean/mechanisms.csv)

Ontario Power Generation withdrew its Kincardine proposal during the review stage. Teck did the same at Frontier, as did Energy East Pipeline Ltd. and TransCanada PipeLines Limited for Energy East. PETRONAS and its partners cancelled the Pacific NorthWest LNG terminal for liquefied natural gas after approval, citing prolonged low prices and changes in the industry. ([PETRONAS, 2017](https://www.petronas.com/media/media-releases/petronas-and-partners-will-not-proceed-pacific-northwest-lng-project)) TC Energy ended Keystone XL after U.S. President Joe Biden revoked the border permit. Crews had already laid about 150 km of pipe in Canada. ([Canada Energy Regulator, 2021](https://www.cer-rec.gc.ca/en/about/news-room/whats-new/2021/cer-continues-oversight-role-kxl.html)) [Construction and approval records](data/clean/approvals.csv)

## Who supported or opposed these projects?

I thought the objections would tell me where each community stood. At Mary River, two submissions from the same community pointed in opposite directions.

The Mittimatalik Hunters and Trappers Organization asked the review board to recommend against the expansion. In his closing statement for the Hamlet of Pond Inlet, Mayor Joshua Arreak backed the expansion and asked the board to give particular weight to the hunters’ concerns about wildlife. ([Mittimatalik, 2022, Para. 10](https://www.nirb.ca/portal/dms/script/dms_download.php?fileid=337609&applicationid=124701#page=5) · [Hamlet of Pond Inlet, 2022, PDF p. 4](https://www.nirb.ca/portal/dms/script/dms_download.php?fileid=337607&applicationid=124701#page=4))

![Of 17 projects, Indigenous participants raised objections on 15 and expressed support on eight. Environmental organizations raised objections on 15 and expressed support on none. Labour organizations raised objections on four and expressed support on seven.](figures/positions.png)

**Figure 1. All eight projects with recorded Indigenous support also drew at least one Indigenous objection.** Blue bars count projects with objections, including requests for changes. Orange bars count projects with support, including conditional support. I count each project once per bar. A project file can include positions on separate applications. A zero means I found no record. [Chart data](data/positions.csv) · [Individual positions](data/clean/organizations.csv)

Indigenous participants raised objections to 15 projects and expressed support on eight. Adding the two bars would give 23, even though I examined only 17 projects. The Qikiqtani Inuit Association helps explain the overlap. At Mary River it urged the board to recommend against Phase 2, yet supported a separate production request after Dan Vandal added safeguards for Inuit rights. ([Qikiqtani Inuit Association, 2022, PDF p. 24](https://www.nirb.ca/portal/dms/script/dms_download.php?fileid=337612&applicationid=124701#page=24) · [Qikiqtani Inuit Association, 2022](https://www.qia.ca/qia-response-to-baffinlands-2022-production-increase-proposal-application/))

The distinction mattered for pipelines too. The Coldwater Indian Band favoured a western route for Trans Mountain to protect its drinking water while withholding support for the expansion itself. The Canada Energy Regulator’s Commission approved that route. ([Coldwater Indian Band, 2021, para. 29](https://apps.cer-rec.gc.ca/REGDOCS/File/Download/4099855#page=10) · [Canada Energy Regulator, 2021, p. 1](https://apps.cer-rec.gc.ca/REGDOCS/File/Download/4105505#page=1))

Environmental organizations also raised objections to 15 projects. Labour organizations objected to four and expressed support on seven. Those counts tell me who spoke up. To find out whose intervention changed the outcome, I compared what each party asked for with the reasons the decision makers gave. [Requests and decisions](data/participants.csv)

## When did an objection stop a project?

The clearest answer came from the vote in Ontario. Ontario Power Generation wanted to bury 200,000 cubic metres of low- and intermediate-level radioactive waste at the Bruce nuclear site in Kincardine. ([Joint Review Panel, 2015, p. i](https://publications.gc.ca/collections/collection_2015/ec/En106-139-2015-eng.pdf#page=11))

Years before the vote, Ontario Power Generation had promised to respect the Saugeen Ojibway Nation’s decision. The Joint Review Panel recorded the company’s agreement to forgo construction at that site without the Nation’s support. The company told the panel it considered the promise a commitment to the Nation, separate from any condition a regulator might impose. ([Joint Review Panel, 2015, p. 302](https://publications.gc.ca/collections/collection_2015/ec/En106-139-2015-eng.pdf#page=326))

On January 31, 2020, the Nation’s members voted against the site by 1,058 votes to 170. Twenty days later, Ontario Power Generation notified Kincardine that it would end the hosting agreement. ([Saugeen Ojibway Nation, 2020](https://www.saugeenojibwaynation.ca/sites/default/files/inline-images/Combined-Saugeen-Official-Results-2020-Clean_LL_0.jpg) · [Kincardine, 2021, p. 23](https://www.kincardine.ca/media/in4djzfo/2020auditedfinancialstatements.pdf#page=28))

The timing alone would have left me wondering why the company abandoned the site. Its annual report answers that question. Ontario Power Generation confirmed that it had honoured its promise. At the company’s request, the federal environment minister ended the assessment in June. ([Ontario Power Generation, 2021, p. 43](https://www.opg.com/documents/2020-annual-report/#page=45))

<details>
<summary>Evidence behind this finding</summary>

Other opponents had sought the same outcome. In 2017, Beverly Fernandez of Stop The Great Lakes Nuclear Dump asked Environment Minister Catherine McKenna to reject the application. Her letter documents the campaign. The company’s account identifies the Nation’s vote as the reason it abandoned this site. ([Fernandez, 2017, p. 2](https://www.stopthegreatlakesnucleardump.com/pdfs/Jan%2012%202017%20Letter%20to%20Minister%20McKenna%20re%20OPG%20Dec%202016%20Report%20FINAL.pdf#page=2) · [Ontario Power Generation, 2020, p. 48](https://www.opg.com/documents/2019-annual-information-form-pdf/#page=50))

</details>

At Ostrander Point in Ontario, the outcome hinged on evidence about a turtle. The Prince Edward County Field Naturalists asked Ontario’s Environmental Review Tribunal to revoke a permit. The proposed wind farm would have generated electricity with nine turbines rated at 22.5 megawatts in total. Its access roads posed a risk to Blanding’s turtles. ([Ontario, 2012, p. 1](https://gileadpower.com/pdf/REA-Ostrander-Point.pdf#page=1) · [2015 ONCA 269, ¶101](https://www.ontariocourts.ca/decisions/2015/2015ONCA0269.pdf#page=32))

Would gates on those roads protect the turtles? The naturalists presented testimony from road ecologist Kari Gunson and turtle specialist Frederic Beaudry. Both warned that even with gates, a modest annual risk could cause serious harm over the life of the wind farm. The tribunal preferred Beaudry’s assessment to a competing prediction of very low road mortality. ([Ontario Environmental Review Tribunal, 2016, ¶72](https://www.omb.gov.on.ca/e-decisions/ERT_eDecisions/201606/ERT13003d1%20%281%29.pdf#page=26) · [Ostrander Point, 2016, ¶130](https://www.omb.gov.on.ca/e-decisions/ERT_eDecisions/201606/ERT13003d1%20%281%29.pdf#page=44))

The Prince Edward County South Shore Conservancy joined the naturalists in seeking revocation. In June 2016, tribunal vice-chairs Heather Gibbs and Robert Wright revoked the approval. ([Ostrander Point, 2016, ¶20](https://www.omb.gov.on.ca/e-decisions/ERT_eDecisions/201606/ERT13003d1%20%281%29.pdf#page=9) · [Ostrander Point, 2016, ¶144](https://www.omb.gov.on.ca/e-decisions/ERT_eDecisions/201606/ERT13003d1%20%281%29.pdf#page=48))

An appeal in Nunavut turned on a different question. Had Canada adequately consulted Inuit before authorizing an offshore survey? The Hamlet of Clyde River, the Nammautaq Hunters & Trappers Organization and Jerry Natanine challenged permission to conduct an offshore seismic survey. The permit covered the use of sound waves to explore beneath the seabed. It gave the companies no authority to drill. ([2017 SCC 40, p. 1069](https://publications.gc.ca/collections/collection_2018/csc-scc/JU1-1-2017-1-4.pdf#page=286) · [National Energy Board, 2014](https://www.cer-rec.gc.ca/en/about/north-offshore/archive/tgs-nopec/environmental-assessment-report/geophysical-operations-authorization-goa-tgs-nopec-geophysical-company-asa-tgs-petroleum-geoservices-pgs-multi-klient-invest-as-mki-northeastern.html))

Writing for a unanimous Supreme Court of Canada, Justices Andromache Karakatsanis and Russell Brown explained that Inuit participants had received no meaningful answers about the effects on marine life. The Crown had failed to consult them adequately about the risks to their treaty rights to hunt and fish. The Court cancelled the authorization. ([2017 SCC 40, paras. 50–53](https://publications.gc.ca/collections/collection_2018/csc-scc/JU1-1-2017-1-4.pdf#page=314))

## Why did two pipeline rulings end differently?

A failure to consult also cost two pipeline projects their federal approvals. Justice Eleanor Dawson helped write both rulings. Only one of the pipelines went into service.

For Northern Gateway, Enbridge planned to move 525,000 barrels of oil a day west to a tanker terminal near Kitimat, British Columbia. A second pipeline would have carried condensate east to dilute heavy oil. ([Northern Gateway, 2010, Section 1.1](https://apps.cer-rec.gc.ca/REGDOCS/File/Download/619887#page=13))

Gitxaala Nation, Haisla Nation and Gitga’at First Nation were among those who challenged Northern Gateway’s approval. In 2016, Justices Dawson and David Stratas concluded that Canada had failed to consult adequately. Justice Ryer dissented. The Federal Court of Appeal sent the application back to Cabinet. ([2016 FCA 187, para. 69](https://publications.gc.ca/collections/collection_2017/cmf-fja/JU1-2-1-2016-4-3.pdf#page=99) · [2016 FCA 187, paras. 325–332](https://publications.gc.ca/collections/collection_2017/cmf-fja/JU1-2-1-2016-4-3.pdf#page=185) · [2016 FCA 187, paras. 343–344](https://publications.gc.ca/collections/collection_2017/cmf-fja/JU1-2-1-2016-4-3.pdf#page=189) · [2016 FCA 187, para. 347](https://publications.gc.ca/collections/collection_2017/cmf-fja/JU1-2-1-2016-4-3.pdf#page=190))

Cabinet could have reopened consultations. Instead, citing risks to wildlife and the hazards of tanker traffic, it directed the National Energy Board to dismiss the application. ([P.C. 2016-1047](https://gazette.gc.ca/rp-pr/p1/2016/2016-12-10/html/order-decret-eng.html))

In 2018, the Federal Court of Appeal ruled on a challenge to the Trans Mountain expansion by Tsleil-Waututh Nation, Raincoast Conservation Foundation, Living Oceans Society and others. Justice Dawson wrote the reasons, with Justices de Montigny and Woods concurring. The court overturned the approval because Canada had fallen short on consultation and the National Energy Board had excluded shipping related to the project from its assessment. ([2018 FCA 153, para. 52](https://publications.gc.ca/collections/collection_2019/cmf-fja/JU1-2-1-2019-2-1.pdf#page=48) · [2018 FCA 153, paras. 764–768](https://publications.gc.ca/collections/collection_2019/cmf-fja/JU1-2-1-2019-2-1.pdf#page=262) · [2018 FCA 153, para. 774](https://publications.gc.ca/collections/collection_2019/cmf-fja/JU1-2-1-2019-2-1.pdf#page=264))

This time Ottawa resumed consultations and the National Energy Board reconsidered marine shipping. Cabinet approved the expansion again in 2019. In May 2024, Trans Mountain opened the expanded system, increasing capacity between Edmonton and Burnaby from 300,000 to 890,000 barrels a day. ([P.C. 2019-820](https://gazette.gc.ca/rp-pr/p1/2019/2019-06-22/html/sup1-eng.html) · [Trans Mountain, 2025, p. 3](https://docs.transmountain.com/Corporate-Reports/TMC-12.31.24-Management-Report-Final.pdf#page=3) · [Canada Energy Regulator, 2024](https://www.cer-rec.gc.ca/en/about/news-room/news-releases/2024/cer-issues-final-authorization-for-trans-mountain-expansion-project-to-operate.html))

The applicants in both cases persuaded the court to overturn an approval. What Cabinet did after each ruling explains why one project had another chance.

## What would Bill C-39 change?

Could Bill C-39 have shortened Trans Mountain’s second review? I can’t put a number of days on it. The bill sets deadlines for pipeline certificate applications. Trans Mountain had already reached a different stage when the court ordered a fresh review.

Bill C-39 received royal assent on December 16, 2026. A separate order sets the start date for the pipeline provisions. In the text the House of Commons passed, the length of new right of way determines who decides. A right of way is the strip of land a pipeline follows. ([Parliament, 2026](https://www.parl.ca/legisinfo/en/bill/45-1/c-39) · [Bill C-39, 2026, cls. 119, 128, 155, 158](https://www.parl.ca/DocumentViewer/en/45-1/bill/C-39/third-reading))

For less than 300 km of new right of way, the Canada Energy Regulator’s Commission normally has 300 days from a complete application to report its decision. At 300 km or more, the Commission has 180 days to send its report to the minister. Cabinet then decides. The minister can extend either reporting deadline by up to 90 days for required Indigenous consultation. ([Bill C-39, 2026, cls. 119, 128, 155, 158](https://www.parl.ca/DocumentViewer/en/45-1/bill/C-39/third-reading))

During Trans Mountain’s second review, the National Energy Board examined shipping while Ottawa consulted Indigenous communities. Finishing the shipping report earlier would still have left Ottawa with a duty to complete those consultations. ([P.C. 2019-820](https://gazette.gc.ca/rp-pr/p1/2019/2019-06-22/html/sup1-eng.html))

## Conclusion

I began by asking whether the interests of the many should outweigh those of the few. At Mary River, the hamlet and the hunters’ organization disagreed about the expansion. I couldn’t tell whose views represented a majority by counting submissions.

I found the strongest evidence that opponents stopped a proposal in two appeals and one community vote. At Kincardine, a promise gave the vote its force. At Ostrander Point and Clyde River, opponents secured orders that cancelled the permits. The two pipelines showed me why I had to follow each ruling through to the next decision. A deadline for a federal report tells me little about whether anyone will ultimately build the project.

*Artificial intelligence tools helped collect records, check calculations and review the writing. No independent human peer review has taken place. [Methods and limitations](methods.md) · [Full research report](report.md)*
