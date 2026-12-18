# Independent reading of the full report

I read the English README in Markdown after recording my first answers for the four figures. I used the linked Alberta notices and chart data for the calculation below. I have not consulted an answer key or other readers’ reviews. This reading covers README.md with SHA-256 `e57e75529a2a570681a0329fc1534097ad6b6cfa0e97c398278c5f0850fa04f6`.

## What I took away

Organized groups sometimes changed what governments approved, where a project went or whether a sponsor pursued a site. The report can show how that happened in particular cases. It cannot tell us how many Canadian projects would have opened without opposition, how much sooner they would have opened or how much income Canadians gained or lost.

The clearest example for me was Kincardine. Ontario Power Generation had agreed to respect the Saugeen Ojibway Nation’s decision. After the vote went against the repository, the sponsor withdrew from that site. The waste still needed managing. At Trans Mountain a court set aside the approval in 2018. The pipeline regained authorization, the regulator later gave weight to Coldwater’s route preference and the expansion opened in May 2024. The 295 days to get the certificate back and the 357 days to restart construction began at the same judgment. Adding them would count much of that time twice. Neither interval establishes how late the pipeline opened.

## What the numbers cover

- The study followed 27 selected files, including older proposals with decisions between 4 November 2015 and 16 December 2026. Some records end earlier. The 17 original leads had all drawn objections. Two entered service, sponsors stopped five, public decisions stopped nine versions and one operating mill closed. Some proposals returned. The ten added files help test other explanations. These choices prevent a national estimate of the effect of opposition.
- In 2025, 359 of 474 active Canadian resource inventory entries exceeded C$100 million in reported capital costs. That snapshot misses earlier exits. Only two of the 17 original leads clearly exceeded the threshold at the first defined proposal, and both predated the study period. Missing or changed estimates leave other cases uncertain.
- Eight original files recorded both Indigenous backing for at least a step and an Indigenous objection. Five had backing for the development itself, and four had such support from an Indigenous body speaking for itself. Different groups could take different positions. Labour bodies backed developments in five files.
- Of 68 selected actions, 27 won relief or received explicit weight in 20 decisions on 13 files. The stricter count of Canadian decisions with a clear remedy and an objection during the study period was 12 on ten files. Adding the initial cost test left only the 2018 Trans Mountain judgment. All 20 decisions preceded the March 2025 change of government. I could draw no comparison of the governments’ performance.
- Alberta’s registry recorded 11 cancellations among 122 qualifying entries in months 13 to 48. Separately, among 51 initial wind and solar rulings in 2023–25, the commission refused four of 24 with a recorded organized objection and three of 26 where none was found. One was unclear. The difference changed direction between periods. The screen included municipalities and people acting jointly. Only three rulings clearly involved one of the three groups studied nationally.
- The financial records and forecasts answer different questions. An asset write-down and an investor’s cash outflow cannot be added up as lost Canadian income. Northern Gateway’s model at an 8% discount rate went from a projected C$23.533 billion net benefit to a C$209 million net loss in 2012 dollars when the assumed oil price gain was removed. Grassy Mountain’s C$77 million a year in projected taxes and royalties depended on the mine opening and coal selling at US$140 a tonne. The panel questioned the forecasts. A shorter review alone could not guarantee financing, a workable construction schedule or a foreign permit.

## How I checked Figure 3

I followed the “Notices” link in the Figure 3 caption under “Alberta comparisons” to `results/auc/notice-sequence.csv`. I kept rows with a dated application notice and a yes or no in `request`. I subtracted the application notice date from the ruling’s issue date in calendar days and sorted each group by that interval. I repeated the calculation keeping only rows with a first hearing notice. The clock still starts at the application notice.

| Group | Files | Middle file numbers and elapsed days | Median days |
| --- | ---: | --- | ---: |
| Recorded objection, application notice | 21 | 27589 took 322 days | 322 |
| None found, application notice | 23 | 29082 took 134 days | 134 |
| Recorded objection, both notices | 20 | 27589 took 322 days and 28325 took 323 days | 322.5 |
| None found, both notices | 5 | 28587 took 312 days | 312 |

For example, file 27589 runs from 31 August 2022 to 19 July 2023. Its 322 days and file 28325’s 323 days occupy the two middle places among the 20 files with a recorded objection and both notices. Their average is 322.5 days. The two gaps are 322 − 134 = 188 days and 322.5 − 312 = 10.5 days. The four medians and group sizes match the last two columns of `data/charts/03-time.csv`. The gaps match the caption at README.md line 88.

## Possible misunderstandings

I found no major unresolved contradiction. The eight and four Indigenous support counts initially looked inconsistent. The distinction between endorsing a step and backing the development as a body resolved that for me. Coldwater’s preference for one route is a helpful example.

The hearing comparison is easy to misread. Only five of the 23 comparison files remain when both notices are required, against 20 of the 21 files with an objection. The regulator may issue a hearing notice partly because someone objected. The smaller gap cannot isolate a delay caused by objections or show how much time a policy change would save. The report is an AI research pilot without human expert review.
