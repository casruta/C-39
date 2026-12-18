# Two mine forecasts answer different questions

Grassy Mountain puts the public revenue claim to a direct test. Ajax shows how much of mined material could have generated sales. These are reconstructions of specific historical proposals. Neither exercise estimates additional Canadian output from approving a mine.

## Grassy Mountain's projected tax base depended on premium coal

The Joint Review Panel reproduced Benga's three scenarios in [Table 23-2](https://static.aer.ca/prd/documents/decisions/2021/2021ABAER010.pdf#page=607). The middle row below was the proponent’s chosen benchmark [K006] [K007] [K013] [K014] [K015] [K016]. The panel considered that benchmark relatively optimistic and found that the company had omitted a lower-quality product forecast [K017] [K023]. Even the lowest row presumes a build. Benga modelled 23 years of operations [K019].

| Benchmark per tonne | Alberta tax | Federal tax | Alberta royalties | Annual total in 2019 C$M | Annual total in 2025 C$M |
|---|---:|---:|---:|---:|---:|
| US$100 | 6 | 10 | 3 | 19 | 22.9 |
| US$140 | 19 | 28 | 30 | 77 | 93.0 |
| US$200 | 38 | 57 | 65 | 160 | 193.2 |

**The original filing resolves an ambiguity in the reasons.** Paragraph 2846 calls these figures net present values, while paragraphs 2798 and 3043 use annual amounts [K026] [K027]. In Benga’s [original response, table 6.3-1](https://open.alberta.ca/dataset/731ed235-94a9-4092-9e21-8266c19a7c1b/resource/87a4e219-5b89-4c15-a8ab-a88558353cb4/download/addendum11.pdf#page=24), the annual and discounted rows are separate. The nine figures reproduced by the panel match the annual rows exactly [K070] [K071] [K073] [K075] [K078]. The final column above multiplies the annual sum by 164.2 ÷ 136.0 using [national CPI](../../data/inputs/national/prices.csv).

| Price per tonne | Alberta tax PV | Federal tax PV | Alberta royalty PV | Combined present value in 2019 C$M at 8% |
|---|---:|---:|---:|---:|
| US$100 | 33 | 49 | 26 | 108 |
| US$140 | 126 | 190 | 187 | 503 |
| US$200 | 274 | 411 | 452 | 1,137 |

The [discounted values](../../results/minerals/grassy-fiscal.csv) cover the full forecast and cannot be added to the annual figures [K072] [K074] [K076]. Municipal taxes were a separate C$11.2 million present value [K022] [K077]. The company modelled an Alberta tax rate of 8% and an exchange rate of US$0.80 per Canadian dollar, retaining a $730 million capital assumption in 2015 terms [K079] [K080] [K081]. The C$1.7 billion described elsewhere as “net current value” remains unreconciled [K024]. This scenario presents the originally projected flows with separate bases. It does not estimate government losses.

The panel found the royalty estimate likely overstated. Benga expected to recover capital before paying royalties, likely five to six years into operations [K028]. Other bituminous coal mines in Alberta together paid about C$6 million in 2019 on a similar volume. The comparison raises questions about a C$30 million average. It does not set a ceiling for a different mine. The company did not submit the underlying feasibility model. The panel also doubted the tax estimates [K008] [K009] [K010] [K011] [K012]. A royalty at a fixed rate on gross sales would ignore the payout issue.

The panel’s summary of the sponsor’s input-output calculation [combined](../../results/minerals/grassy-model.csv) C$163 million in Alberta and C$47 million in British Columbia for construction GDP, then C$95 million and C$38 million per operating year. The total of 1,535 construction person-years and 860 operating person-years per year includes supplier and induced work. The separate estimate of about 400 operating workers cannot be added to that count [K001] [K002] [K003] [K004] [K005] [K018] [K021] [K025]. An earlier response had C$335 million of construction GDP and 2,135 person-years with the same operating estimates [K082] [K083] [K084] [K085] [K086] [K087] [K088] [K089]. We use the later hearing summary for the construction comparison. The GDP table does not securely establish the same price base as the tax table. Worker displacement, long-run water treatment and potential losses to tourism and recreation remain unpriced [K020] [K029] [K030].

**The economic objections mattered to the panel's reasoning, but they do not explain the refusal by themselves.** The panel agreed with the coalition's challenge on royalties and addressed the Canadian Parks and Wilderness Society's argument about coal quality [B024] [B025]. It said it would reach the same result even granting the forecast benefits. Water quality and westslope cutthroat trout were decisive [B026] [B027] [B028]. The [case history](mines.md#grassy-mountain-grm) distinguishes these grounds from later exploration.

## Ajax's metal sales depended on recovery, contract terms and timing

The [February 2016 feasibility update](https://amemining.com/site/assets/files/5748/m3-pn150140-ajax-ni-43-101_rev-0.pdf#page=309) reports **US$9,806.3 million in gross revenue over 18 years**. That averages US$544.8 million per nominal mine year. The same study estimates US$4,158.7 million of earnings before interest, taxes, depreciation and amortization and US$718 million in total income taxes [K042] [K048] [K051]. Its 8% net present values were US$429.4 million before tax and US$215.6 million after tax. First Nations royalty allowances were in overhead [K049] [K050] [K054]. No federal and provincial split is established. The 23-year assessment case has a different scope [B519].

The following steps [reconcile the physical inputs](../../results/minerals/ajax-checks.csv) rather than treating all copper in the ground as a sale.

1. The mine plan sends 426.293 million tonnes of ore, averaging 0.29% copper, to the mill. At that rounded grade, ore contains about 2,725 million pounds of copper. Feed begins during ramp-up, varies in grade and falls in the last year [K037] [K038] [K042].
2. The report projects production of 2,312.771 million pounds of copper, a rough check of 84.9% recovery using the rounded grade. The study itself gives **85.9% copper recovery and 85.1% gold recovery** [K063] [K064]. Inverting the copper calculation at the stated recovery implies a head grade of about 0.2865%, which rounds to the reported grade. The six geological units have copper recoveries of 80.2% to 89.5% and gold recoveries of 76.8% to 88.1% [K034] [K035] [K036] [K043] [K060] [K061] [K062].
3. Buyers pay for 2,214.7 million pounds of copper, about 95.76% of production. The study gives an illustrative 96% payable fraction and 0.25% concentrate losses. Payability for precious metals varies with grade. Use the final payable quantities of 2,165.7 thousand ounces of gold and 1,167.2 thousand ounces of silver [K033] [K041] [K053] [K058] [K059]. Reapplying recovery or deducting the same losses again would understate value.
4. Value those quantities at US$3.21 per pound of copper, US$1,200 per ounce of gold and US$16 per ounce of silver [K044] [K045] [K046]. The US$17 silver price belongs to the reserve model [K032]. Long-run prices give US$9,726.7 million, US$79.6 million below the published forecast. The sponsor used a varying price series [K039] [K056] [K057]. Annual payable quantities and settlement timing are insufficient to attribute the residual precisely.

The [price check](../../results/minerals/ajax-price.csv) holds the reported quantities and precious metal prices fixed. A 20% change in copper price follows the outer shocks in Figure 22-3. It is a sensitivity calculation, with no probabilities or change in mine design.

| Copper price in US$ per pound | Lifetime payable metal value, US$M | Average per nominal year, US$M |
|---|---:|---:|
| 2.568 | 8,304.9 | 461.4 |
| 3.210 | 9,726.7 | 540.4 |
| 3.852 | 11,148.5 | 619.4 |

Gross metal value is before costs. The study identified treatment and refining terms and US$1,116 million of offsite costs **within** US$5,648 million in operating expenses. Subtracting reported expenses from revenue comes within US$0.4 million of reported earnings, consistent with rounding [K040] [K048] [K051]. Initial and sustaining capital were US$1,307 million and US$358 million with a rounded total of US$1,666 million [K052]. The model used C$1.20 per US dollar for cost estimates and sets out the end of the third quarter of 2015 as the basis for capital costs [K047] [K065] [K066]. That is a modelling convention, unsuitable for translating 18 years of unrealized sales into historical Canadian flows.

The company’s own chart puts pre-tax NPV below zero under the 20% copper price reduction [K055]. A favourable decision would still have left price, cost, financing and land-use constraints. The [regulatory history](mines.md#ajax-mine-ajx) supplies evidence of actual opposition, local benefits under negotiation and separate refusal grounds. No share of annual sales, forecast tax or project NPV can be assigned to an organization.

<!-- generated evidence links -->

[B024]: ../evidence/B-00.md#b024
[B025]: ../evidence/B-00.md#b025
[B026]: ../evidence/B-00.md#b026
[B027]: ../evidence/B-00.md#b027
[B028]: ../evidence/B-00.md#b028
[B519]: ../evidence/B-05.md#b519
[K001]: ../evidence/K-00.md#k001
[K002]: ../evidence/K-00.md#k002
[K003]: ../evidence/K-00.md#k003
[K004]: ../evidence/K-00.md#k004
[K005]: ../evidence/K-00.md#k005
[K006]: ../evidence/K-00.md#k006
[K007]: ../evidence/K-00.md#k007
[K008]: ../evidence/K-00.md#k008
[K009]: ../evidence/K-00.md#k009
[K010]: ../evidence/K-00.md#k010
[K011]: ../evidence/K-00.md#k011
[K012]: ../evidence/K-00.md#k012
[K013]: ../evidence/K-00.md#k013
[K014]: ../evidence/K-00.md#k014
[K015]: ../evidence/K-00.md#k015
[K016]: ../evidence/K-00.md#k016
[K017]: ../evidence/K-00.md#k017
[K018]: ../evidence/K-00.md#k018
[K019]: ../evidence/K-00.md#k019
[K020]: ../evidence/K-00.md#k020
[K021]: ../evidence/K-00.md#k021
[K022]: ../evidence/K-00.md#k022
[K023]: ../evidence/K-00.md#k023
[K024]: ../evidence/K-00.md#k024
[K025]: ../evidence/K-00.md#k025
[K026]: ../evidence/K-00.md#k026
[K027]: ../evidence/K-00.md#k027
[K028]: ../evidence/K-00.md#k028
[K029]: ../evidence/K-00.md#k029
[K030]: ../evidence/K-00.md#k030
[K032]: ../evidence/K-00.md#k032
[K033]: ../evidence/K-00.md#k033
[K034]: ../evidence/K-00.md#k034
[K035]: ../evidence/K-00.md#k035
[K036]: ../evidence/K-00.md#k036
[K037]: ../evidence/K-00.md#k037
[K038]: ../evidence/K-00.md#k038
[K039]: ../evidence/K-00.md#k039
[K040]: ../evidence/K-00.md#k040
[K041]: ../evidence/K-00.md#k041
[K042]: ../evidence/K-00.md#k042
[K043]: ../evidence/K-00.md#k043
[K044]: ../evidence/K-00.md#k044
[K045]: ../evidence/K-00.md#k045
[K046]: ../evidence/K-00.md#k046
[K047]: ../evidence/K-00.md#k047
[K048]: ../evidence/K-00.md#k048
[K049]: ../evidence/K-00.md#k049
[K050]: ../evidence/K-00.md#k050
[K051]: ../evidence/K-00.md#k051
[K052]: ../evidence/K-00.md#k052
[K053]: ../evidence/K-00.md#k053
[K054]: ../evidence/K-00.md#k054
[K055]: ../evidence/K-00.md#k055
[K056]: ../evidence/K-00.md#k056
[K057]: ../evidence/K-00.md#k057
[K058]: ../evidence/K-00.md#k058
[K059]: ../evidence/K-00.md#k059
[K060]: ../evidence/K-00.md#k060
[K061]: ../evidence/K-00.md#k061
[K062]: ../evidence/K-00.md#k062
[K063]: ../evidence/K-00.md#k063
[K064]: ../evidence/K-00.md#k064
[K065]: ../evidence/K-00.md#k065
[K066]: ../evidence/K-00.md#k066
[K070]: ../evidence/K-00.md#k070
[K071]: ../evidence/K-00.md#k071
[K072]: ../evidence/K-00.md#k072
[K073]: ../evidence/K-00.md#k073
[K074]: ../evidence/K-00.md#k074
[K075]: ../evidence/K-00.md#k075
[K076]: ../evidence/K-00.md#k076
[K077]: ../evidence/K-00.md#k077
[K078]: ../evidence/K-00.md#k078
[K079]: ../evidence/K-00.md#k079
[K080]: ../evidence/K-00.md#k080
[K081]: ../evidence/K-00.md#k081
[K082]: ../evidence/K-00.md#k082
[K083]: ../evidence/K-00.md#k083
[K084]: ../evidence/K-00.md#k084
[K085]: ../evidence/K-00.md#k085
[K086]: ../evidence/K-00.md#k086
[K087]: ../evidence/K-00.md#k087
[K088]: ../evidence/K-00.md#k088
[K089]: ../evidence/K-00.md#k089
