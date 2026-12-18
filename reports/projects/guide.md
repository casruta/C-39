# A reader’s guide to the project files

Start with the [article](README.md) for the stories or [outcomes.csv](data/outcomes.csv) for one row per project. The article and the table cover the same 17 projects. The [PDF brief](brief.pdf) summarizes the wider study.

## Three ways to check a claim

| Question | File to open | What to look for |
| --- | --- | --- |
| What would the project have built or produced? | [Project outcomes](data/outcomes.csv) | Find the project name. Read `proposed_work`, `group_action` and `documented_result` together. The `stage` column shows whether the proposal ended during review, after approval or during construction, or whether the facility opened or closed. |
| Who intervened, and how? | [Actions](data/actions.csv) | Filter the 210 entries by `project_id` or `actor`. An objection can concern one route, a permit condition or the whole development. |
| What did a court, regulator or developer actually decide? | [Reviewed requests](data/participants.csv) and [decisions](data/rulings-reviewed.csv) | Match `event_id` across the two files. Several groups can share a ruling. These files cover the decisions examined in detail. |

Each `sources` cell lists document references separated by a vertical bar. Find each code in the [source index](data/sources.csv). The `url` column opens the original publisher’s document. The `locator` column gives the page, paragraph or section. One document can supply several passages.

## Try one case

Search for `OST` in the project outcomes. Ostrander Point was a plan for nine wind turbines. The Prince Edward County Field Naturalists appealed the approval and presented evidence about the danger to turtles. The tribunal revoked the approval.

1. [The original approval](https://gileadpower.com/pdf/REA-Ostrander-Point.pdf) lists nine turbines and 22.5 megawatts of capacity. Its source code is `C308`.
2. In [actions.csv](data/actions.csv), look for `A-4c748e147897` to see what the naturalists asked for. The matching request is `R1-30` in [participants.csv](data/participants.csv).
3. Look up `E-c5c73242be6b` in [rulings-reviewed.csv](data/rulings-reviewed.csv). The [tribunal’s order](https://www.omb.gov.on.ca/e-decisions/ERT_eDecisions/201606/ERT13003d1%20%281%29.pdf#page=48) gives the result in paragraph 144, indexed as `C345`.

## Why there are more files

The [project list](data/projects.csv) includes ten additional comparisons. Select `lead` in the `selection` column for the 17 projects. The [methods](methods.md) explain the selection rules and the separate study of 51 Alberta wind and solar rulings. The similarly named [rulings.csv](data/rulings.csv) belongs to that Alberta comparison.

The [chart data](data/positions.csv) count files where organizations supported or challenged a project. One project can appear in both columns. The [editorial review](review/reading.md) records what a reader understood, and [check.py](check.py) checks the published numbers and reviewed files.

## How the research becomes an article

The blog keeps the article, selected records and one printable brief here. Its [French translation](../../translations/projects.fr.json) pairs each English line with its French version. The [page template](../../src/posts/canadian-development-projects.njk) displays the article. The [editorial tools](../../docs/analysis/PLAIN_LANGUAGE.md) describe the writing and review standards.

The separate research workspace has a larger archive. Its `research/cases/` folder contains case histories and `research/evidence/` contains passages from the sources. The original downloads stay in `sources/local/`. The analysis scripts turn extracts from `data/` into tables in `results/`. The `build/` folder contains the searchable study, the PDF brief and a database. The blog links to publishers so readers can verify individual rulings without downloading the archive.
