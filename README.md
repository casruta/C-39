# Bill C-39: Who’s standing in the way of Canadian projects?

[Read the English edition on GitHub](reports/projects/README.md) · [Lire la version française sur GitHub](reports/projects/article.fr.md)

[Read the published article](https://casruta.github.io/posts/canadian-development-projects/) · [Lire en français](https://casruta.github.io/fr/posts/canadian-development-projects/) · [Browse the data](https://casruta.github.io/posts/canadian-development-projects/data/) · [Search the sources](https://casruta.github.io/posts/canadian-development-projects/sources/)

When members of the Saugeen Ojibway Nation voted against a nuclear waste repository at Kincardine, Ontario Power Generation honoured its promise and dropped the site. Opponents of Energy East won a new hearing panel. The pipeline application stayed open.

I traced [16 objections](reports/projects/data/participants.csv) to [12 Canadian decisions on 10 projects](reports/projects/data/rulings-reviewed.csv). Four decisions changed how a review ran. To find out who ultimately stopped a proposal, I followed each case through the decisions that came next.

Of the 17 Canadian projects I examined, 14 proposals ended, two pipelines entered service and one operating mill closed. I selected projects that drew objections, so these cases cannot establish a national cancellation rate.

## Where to start

| What would you like to check? | Open |
| --- | --- |
| Read the article on GitHub | [English README](reports/projects/README.md) · [French edition](reports/projects/article.fr.md) |
| See what each developer proposed and what happened | [17 project outcomes](reports/projects/data/clean/outcomes.csv) · [Full case accounts](reports/projects/report.md) |
| Identify the people and organizations involved | [Interventions and limits](reports/projects/data/clean/mechanisms.csv) · [Decisions](reports/projects/data/clean/approvals.csv) · [Judges and rulings](reports/projects/data/clean/judgments.csv) |
| Check the chart or the bill | [Chart counts](reports/projects/data/positions.csv) · [210 recorded actions](reports/projects/data/clean/organizations.csv) · [Legislative provisions](reports/projects/data/clean/legislation.csv) |
| Get the data without source documents | [Nine clean CSV tables](reports/projects/data/clean/) · [Download all nine as a ZIP](https://raw.githubusercontent.com/casruta/C-39/main/downloads/article-tables.zip) |
| Trace a claim to a document | [Source library by project](reports/projects/sources/README.md) · [943 references and verification results](downloads/article-references.csv) · [Claim register](reports/projects/verification/claims.csv) |
| Check how I counted or interpreted the evidence | [Methods](reports/projects/methods.md) · [Review findings](reports/projects/verification/review-report.md) · [Editorial review](reports/projects/review/reading.md) |

### How to verify one finding

Start with Kincardine in [the interventions table](reports/projects/data/clean/mechanisms.csv), row `M10`. Follow the source IDs to [the Kincardine file](reports/projects/sources/by-project/KIN.md). The panel recorded Ontario Power Generation’s commitment in `C208`. The vote appears in `C223` and `C226`. The municipality recorded the termination notice in `C229`. Ontario Power Generation explained why it honoured the vote in `C231`. This sequence distinguishes the vote from other campaigns against the site.

## Wider study

The [complete study](study/README.md) covers [27 case files](study/research/cases/README.md), including the 17 selected for the article. It contains 436 action records, 799 events and 615 measures. The two collections overlap. Use the article tables to reproduce the published chart.

- [Data dictionary](study/data/README.md) · [Input tables](study/data/inputs/README.md) and [what they contain](study/data/inputs/SUMMARY.md) · [Coded evidence](study/data/records/) · [Results](study/results/)
- [Full source register with 3,505 references](downloads/study-references.csv) · [Passages by collection](study/research/evidence/README.md) · [Original source locations and terms](study/sources/README.md)
- [Research questions](study/research/questions.md) · [Case selection](study/protocol/pilot.md) · [Analysis code](study/analysis/) · [Review records](study/review/) · [Limitations](study/progress/STATUS.md)

The wider register identifies 1,406 distinct file contents by SHA-256. Several passages can come from one document. The public archive includes the analytical inputs, extracts, citations, retrieval instructions and checksums. Original submissions and publisher downloads stay with their publishers because reuse terms vary and some files contain personal details. See [how to retrieve and verify originals](study/REPRODUCE.md). A publisher may change or remove a file.

## Downloads

[Study brief](reports/projects/brief.pdf) · [Court and tribunal guide](downloads/rulings.pdf) · [Original research plan](downloads/research-plan.pdf) · [Research design brief](downloads/design-brief.pdf)

[SQLite database](https://raw.githubusercontent.com/casruta/C-39/main/downloads/projects.sqlite) · [Offline study reader](https://raw.githubusercontent.com/casruta/C-39/main/downloads/study.html) · [Checksums](downloads/SHA256SUMS) · [Download this repository](https://github.com/casruta/C-39/archive/refs/heads/main.zip)

Save the HTML file and open it locally in a browser. The reader includes 68 documents and 99 tables. Links to external publishers require a connection.

## Editing the published article

The English and French editions in this archive match the [blog source for this release](https://github.com/casruta/casruta.github.io/tree/b182036016e32dfd384e3bf63dd834190d106ea8/reports/projects). GitHub Pages publishes from the blog repository. This archive also contains the wider study.

**For a change to the live article, edit the drafts in the blog repository.**

- [Edit the English draft](https://github.com/casruta/casruta.github.io/edit/main/reports/projects/narrative/en.md) · [Edit the French draft](https://github.com/casruta/casruta.github.io/edit/main/reports/projects/narrative/fr.md)
- [View the generated article README](https://github.com/casruta/casruta.github.io/blob/main/reports/projects/README.md) · [Follow the bilingual editing and review instructions](https://github.com/casruta/casruta.github.io/blob/main/reports/projects/narrative/README.md)

Preserve citation markers such as `{{C208}}` and keep the two drafts aligned by line. Regenerate the README, French translations and source guides in the blog repository. A direct edit to the generated README will fail the publication checks. The blog requires a fresh review before publication.

## Checking this archive

Run these commands from the repository root with Python 3.12. The first command checks both article editions, linked evidence and the reviewed data. The study rebuild uses the [pinned dependencies](study/requirements.txt) and Pandoc described in the [reproduction guide](study/REPRODUCE.md).

```sh
python3 -B reports/projects/verification/validation.py
sha256sum -c downloads/SHA256SUMS
cd study
python3 -B analysis/build.py --publish
python3 -B analysis/verify.py --media
python3 -B analysis/input_guide.py --check
cd ..
python3 -B export.py
git diff --exit-code
```

The files under `docs/analysis`, `scripts`, `src` and `translations` preserve the blog inputs needed to check the reviewed edition. The wider study has its own pinned tools under `study/docs`. Run website builds and publishing commands in the blog repository.
