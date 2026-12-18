# When did an intervention matter?

**Link the request to a specific decision, then check whether the decision constrained construction or service.** The first link can be strong while the second remains open. Neither establishes what Canadian income would have been in the alternative history.

## How the ratings work

The unit is an actor or identified coalition pursuing a particular objective on a particular occasion. The dates refer to the action where available and sometimes to the official record documenting it. The record’s capacity and qualification fields identify the distinction. Opposition to a project, an objection to its design, conditional support and advocacy for a process can coexist. An exercise of Indigenous jurisdiction or treaty rights has legal significance separate from the direction of the position.

| Grade | Evidence for this objective | What remains open |
| --- | --- | --- |
| Direct | The decision granted identifiable relief, or a documented commitment made an action determinative of that step. | One of several applicants can win on another party’s ground. Several other steps may still be necessary. |
| Substantial | Reasons explicitly relied on the evidence or accepted a material argument. | The decision-maker might have had independent reasons. |
| Contributory | A documented change is linked to the intervention alongside other inputs, with weaker evidence of weight. | The record does not isolate its marginal contribution. |
| Uncertain | The action is documented. The link to the outcome cannot be resolved. | Chronology or a claim of influence alone is insufficient. |
| None | The specific request failed or the asserted influence is contradicted in the reviewed record. | The same participant could have achieved another objective. |
| Unassessed | The question became moot, remained pending or had no suitable determination. | Do not group this with a denial. |

These categories separate direct relief from the stronger claim that an organization independently stopped an investment. Use the [adjudicated action register](../results/review/actions.csv) for the reviewed subset. The [full ledger](../results/cases/actions.csv) preserves original collector grades to make revisions traceable. A missing reviewed grade means single-coded. No grade is a numerical probability.

## Independent comparisons

Each of 68 selected actions in 19 files had a collector judgement and a second rating. Separate readers received 34 actions each without the collector grades. The packets contain the actor, action, objectives and selected evidence. That framing can induce agreement. These were AI readers with a common research design. Selection favoured important or disputable actions, with clusters within cases. No sampling interval or claim about all organizations is warranted.

| Comparison | Exact matches | Agreement | Cohen’s κ |
| --- | ---: | ---: | ---: |
| Six contribution categories | 55 of 68 | 80.9% | 0.754 |
| Documented change, grouping the first three grades | 64 of 68 | 94.1% | 0.882 |
| Six grades among actions in period | 48 of 56 | 85.7% | 0.814 |
| Project eligibility in the paired packets | 23 of 24 | 95.8% | 0.890 |

Cohen’s κ subtracts agreement expected from the two sets of category frequencies and divides by the agreement still possible above that expectation. Expected exact agreement was 22.3% for six grades. Positive agreement was 83.3% for direct, 81.8% for substantial and 53.8% for uncertain, calculated as twice the matches divided by the number of times either reader assigned the category. High aggregate agreement can hide weaknesses in rare categories. [Cross-tabulations](../results/review/confusion.csv) · [Class checks](../results/review/agreement-by-class.csv) · [Code](../analysis/paired.py)

A third reading resolved all 13 differences without retroactively changing the first ratings. For example, a denied extension and a granted request for further assessment at Northern Pulp concern different objectives. At Northern Gateway, judicial relief for several applicants does not establish that their individual grounds carried the judgment. The sole eligibility difference, ACE, remains indeterminate after confirming investment because the earlier terminal concept leaves the first scope uncertain. [Reasons](../review/adjudication/decision.md) · [Item decisions](../review/adjudication/resolutions.csv) · [Eligibility](../results/review/eligibility.csv)

### Reconstructing the 20 decisions

Of the 68 reviewed actions, 30 received a direct or substantial grade. Three decisions predate the window. They concerned Kiggavik’s recommendation, the Boat Harbour law and the Ostrander Point appeal. The 27 remaining records comprise 18 grants of relief and nine explicit uses of evidence. The [crosswalk](../data/design/decision-links.csv) assigns one event ID per decision. Combining four participants in a single order and four other pairs reduces 27 to 20.

| Restriction applied to the original review | Action records | Decisions | Files |
| --- | ---: | ---: | ---: |
| Decision in period, any position | 27 | 20 | 13 |
| Objection or opposition only | 24 | 17 | 12 |
| Also require action in period | 19 | 15 | 11 |
| Also require Canadian authority or sponsor and resolved scope | 16 | 12 | 10 |
| Also require a confirmed initial Canadian cost above C$100 million | 2 | 1 | 1 |

The counts above are successive. Other checks start again from 20. Keeping only direct relief gives 13. Keeping only initial agreement gives 17. Removing Mary River gives 16. Removing a provisional Grassy Mountain remedy gives 19. The two Keystone XL decisions are US rulings. Distinct recommendations, ministerial decisions and later legal orders can be causally connected. Twenty decisions do not constitute twenty independent investment outcomes. [All definitions and groups](../results/decisions/sensitivity.csv) · [Rulings and limits](../results/decisions/decisions.csv)

## A separate check on support

The [first independent reading](../review/support/review.md) assessed 41 candidates and found 22 endorsements of development including two with individual voices. Four institutional readings conflicted with more specific accounts of the position. A separate audit recovered one [Grassy Mountain union letter](../review/support/additional.md) and five [Saguenay union briefs](../review/support/saguenay.md). A sixth Saguenay brief gave an operator’s personal view. Those supplements preserve the original packet and add six qualifying actions. After all exclusions the institutional count is 22 actions on eight different files. Fifteen actions involve labour, including two briefs from Local 791. Seven involve Indigenous institutions.

The [scope comparison](../results/review/support-summary.csv) separates design and procedure from support for a project. Three Nations at Grassy Mountain were described as supportive early in the report. More specific passages describe non-objection. Those are not interchangeable. Equity proponents and a conditional commitment to invest count in the main institutional definition. They remain separately identifiable. The dated record can undercount positions first reported without a reliable action date, as [Trans Mountain illustrates](cases/legal.md#trans-mountain-expansion).

## Independent checks against incentives

| Participant | What its statement can establish | Check against other records |
| --- | --- | --- |
| Developer and consultant | Intended investment, sales case or expectation of approval | Compare Gateway price and substitution assumptions with panel findings, and Ajax payable output with the technical study. An announced budget can change. |
| Environmental organizations | The submission, evidence or campaign they made | Trace the Grassy Mountain trout argument to the ruling. Federal technical evidence also identified risk, so sole credit is unwarranted. |
| Indigenous governments, councils and associations | The mandate, rights, remedies and stated objectives of the named body | Contrast Coldwater’s filing with the route chosen, and Kincardine’s vote with the host commitment. Keep elected, hereditary, individual, shareholder and coalition roles distinct. |
| Labour organizations | The local’s mandate, proposal or expressed opposition | Contrast employment arguments in French BAPE briefs with UQAM’s faculty union resolution and the actual refusals. A worker’s submission cannot establish a union vote. |
| Public authorities | The operative decision, rules, fiscal transactions or administrative labels | Check consultation against reasons on review, and Alberta cancellation labels against sponsor disclosures and subsequent construction. |
| Parties and policy advocates | A proposed mechanism for changing review times | [Test the statutory language](policy.md) against the historical binding constraint. A change of government does not supply an untreated group. |

These checks identify claims that need corroboration. They do not assign credibility weights by affiliation. The Alberta regulator’s [cost orders](../data/inputs/auc/orders.csv) quantify allowed participation expenses. No comparable census of privately financed organizing or confidential agreements was available. An award is neither a campaign donation nor evidence that the recipient determined the result.
