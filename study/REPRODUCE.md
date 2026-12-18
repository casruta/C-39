# Using the research edition

Read the [main report](README.md), [all 15 answers](research/questions.md), [case index](research/cases/README.md) and [study limits](progress/STATUS.md). The source of truth for each version is the Git commit with its review record. The HTML, PDF and SQLite editions can be generated locally. The build does not publish to any service.

## Rebuild offline from a checkout

Use Python 3.12.14 on Linux for the checked environment. Install the [tested packages](requirements.txt) into a clean virtual environment. Core analysis uses standard Python modules and the chart dependencies. The optional reader requires Pandoc 3.1.11.1 on the executable path. The brief uses ReportLab. Some additional source checks require Poppler, curl and original downloads. No network access is used by the commands below after dependency installation.

~~~sh
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python -B analysis/build.py
python -B analysis/verify.py
~~~

The build regenerates the quantitative tables, citation pages, project navigator, charts and SQLite database. It starts from the recorded extracts and coding packets. Independent reviews are kept fixed. An offline rebuild cannot reperform a human judgement, access an unavailable filing or regenerate every research search from the internet.

To also prepare the illustrated summary and the searchable edition, use the following instead of the final two commands.

~~~sh
python -B analysis/build.py --publish
python -B analysis/verify.py --media
~~~

Open the local build/study.html with JavaScript enabled, build/brief.pdf or build/projects.sqlite. The reader is self-contained. Original documents open on their publishers’ sites when selected. CSV downloads contain source text. Use a text editor or import with automatic spreadsheet formula evaluation disabled. The offline reader is a static research tool. It sends no queries to external services.

The release was also exercised using Node 24 and jsdom 26.1.0. The optional browser-model test runs entirely locally. For example, after installing jsdom in an isolated test directory, use the following.

~~~sh
NODE_PATH=/path/to/test/node_modules node tests/reader.cjs
~~~

The 16 project tests, 14 economic-model tests and 44 harness tests are separate from receipt checks. The [release lock](review.json) records SHA-256 values, reader interpretations and the small-baseline decision. A changed chart, caption or other reviewed file requires inspection. Differences in FreeType, fonts, Python or rendering libraries may change PNG bytes. Verify these differences before renewing approval. There is no command to overwrite the review during a build.

## How the repository fits together

| Directory | Role |
| --- | --- |
| [Protocol](protocol/pilot.md) | Pilot rules, comparator selection, Alberta extensions and the earlier full plan |
| [Source register](sources/README.md) | Publisher links, edition sizes, retrieval metadata and preservation instructions |
| [Data guide](data/README.md) | Field definitions, units and record relationships |
| [Analysis](analysis/build.py) | Ordered build and optional source checks. Original extracts are separate from analytical calculations. |
| [Results](results/cases/cases.csv) | Generated CSV results grouped by analysis. The reader also offers named CSV downloads. |
| [Review](review/reading.md) | Frozen first readings, disagreements, corrected classifications, verification and comprehension tests |
| [Progress](progress/STATUS.md) | Gaps, stop rules and instructions for the next edition |
| [Harness](protocol/harness.md) | The pinned reporting and analysis tools. See AGENTS.md for local instructions. |

## Query the database

The database uses UTF-8. It stores the original CSV values as text, preserving partial dates, signed amounts, stated precision and empty fields. The dated_measures view offers an approximate numeric cast for exploration. Use decimal arithmetic on the source strings for published money. The catalogue lists the input path, row count and SHA-256 for each imported table. Source references identify passages. They need not represent different documents.

~~~sql
-- Count shared decisions once. A decision may involve several classes.
SELECT COUNT(DISTINCT linked_decision) AS decisions,
       COUNT(DISTINCT project_id) AS files
FROM interventions WHERE linked_decision IS NOT NULL;

-- Recover the reviewed intervention, dated decision and limits.
SELECT project_id, actor, objective, reviewed_grade, decision_date, decision
FROM interventions
WHERE linked_decision IS NOT NULL AND project_id = 'TMX'
ORDER BY decision_date, actor;

-- Follow every original case citation attached to this action.
SELECT DISTINCT i.actor, i.date, s.source_id, s.locator, s.url
FROM interventions i JOIN cited_sources s USING(record_id)
WHERE i.project_id = 'GRM' AND i.actor_class = 'labour';

-- Use rows with positive evidence of awards. Absence of an order stays unknown.
SELECT initial_file, plant, total_cad FROM regulatory_costs
WHERE total_cad IS NOT NULL ORDER BY CAST(total_cad AS REAL) DESC;

-- List research gaps for a comparison case.
SELECT channel, coverage, gap FROM searches WHERE project_id = 'TRV';
~~~

The citations bridge expands project, action, event and measurement source lists. Reviewed evidence can extend that list. Read the reviewed_sources column for adjudication references. Actor identifiers hash the exact category and label. They keep an individual and a coalition separate and do not resolve every alias. The regional view contains more than one row for a shared project. Use the unexpanded project table to count investments.

## Optional checks on the original files

The portable release omits the large raw collection. On a machine with the saved collections in sources/local, use the following.

~~~sh
python -B analysis/verify.py --originals --media
~~~

To retrieve just two public originals into an empty comparison directory and verify their edition hashes, use the following. A full download can require several gigabytes and many public requests. Omit the filter only if you intend to attempt that download. The checker reports changed or unavailable responses.

~~~sh
python -B analysis/receipts.py --retrieve --only N2024.html B199 --destination build/refetch
~~~

The unfiltered retrieval destination defaults to sources/local. The checker retains incompatible responses outside the approved edition. The [audit scripts](analysis/verify.py) test the tables from held originals independently of the compact rebuild. Use the extract scripts on a disposable working copy when refreshing inputs. The registry scripts take a folder containing the original filenames. The mine extractor expects B199.pdf, B481.pdf and FXA.json together. Do not replace the approved inputs with revised public data without a new edition.

## Restore a standalone Git bundle

The ZIP contains files from a single commit. The Git bundle includes the main branch and research history. The following sequence creates a new local clone from the bundle while preserving all commits.

~~~sh
git clone canada-major-projects-and-interventions.bundle canada-major-projects-and-interventions
cd canada-major-projects-and-interventions
git remote rename origin archive
git fsck --full
python -B analysis/verify.py
~~~

If publishing to a new private GitHub repository from an account with repository creation rights, the following command creates it and pushes the checked branch. For an existing empty destination, set the origin to its URL and push main without force. The local build does neither automatically.

~~~sh
gh repo create canada-major-projects-and-interventions --private --source=. --remote=origin --push
~~~
