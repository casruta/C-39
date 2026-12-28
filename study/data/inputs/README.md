# Input tables

These 26 tables are the starting point for the counts and comparisons in the study. Scripts made them from public registries and documents. Use the [dictionary](dictionary.csv) for every column, its unit and what a blank means. The [summary](SUMMARY.md) shows what the tables cover and what looks odd in them.

## Tables

| Table | What one row shows | Rows |
| --- | --- | ---: |
| [alberta/calendar.csv](alberta/calendar.csv) | Endings of proposals above CAD 100 million, by dating method and year | 40 |
| [alberta/coverage.csv](alberta/coverage.csv) | One registry snapshot, with its number of listings and gaps | 175 |
| [alberta/history-flags.csv](alberta/history-flags.csv) | How well the stage logs agree with the monthly listings | 9 |
| [alberta/horizon.csv](alberta/horizon.csv) | Outcomes 12 to 60 months after the first listing | 84 |
| [alberta/linkage.csv](alberta/linkage.csv) | Counts of IDs and rows in the history and the current files | 8 |
| [alberta/screen-carry.csv](alberta/screen-carry.csv) | Projects first listed before 2017 and still listed after November 4, 2015, by cost cut | 60 |
| [alberta/screen-new.csv](alberta/screen-new.csv) | Projects first listed from 2017 on, by cost cut | 150 |
| [alberta/trends.csv](alberta/trends.csv) | Proposals first listed from 2017 on, by year, sector and period | 20 |
| [auc/documents.csv](auc/documents.csv) | One Commission document used in the comparison | 191 |
| [auc/hearing-index.csv](auc/hearing-index.csv) | One notice of hearing | 36 |
| [auc/matches.csv](auc/matches.csv) | One ruling and its match in the Alberta registry | 51 |
| [auc/notices.csv](auc/notices.csv) | The earliest notice of application in one proceeding | 45 |
| [auc/orders.csv](auc/orders.csv) | One amount ordered in a cost decision | 51 |
| [auc/titles.csv](auc/titles.csv) | One wind or solar decision report and the result of the title screen | 309 |
| [mine/exchange.csv](mine/exchange.csv) | Annual average exchange rate | 9 |
| [mine/reconciliation.csv](mine/reconciliation.csv) | Projected payments in one year, with the printed total beside the sum of its parts | 25 |
| [national/mpipairs.csv](national/mpipairs.csv) | Projects grouped by how they moved since the previous inventory | 16 |
| [national/mpistock.csv](national/mpistock.csv) | Projects and value above one cost cut, for one group | 168 |
| [national/prices.csv](national/prices.csv) | Two price indexes for one year | 36 |
| [registry/bc.csv](registry/bc.csv) | British Columbia projects grouped by status and First Nation fields | 10 |
| [registry/iaac.csv](registry/iaac.csv) | Federal assessments grouped by start period, group and state | 249 |
| [registry/iaac-named.csv](registry/iaac-named.csv) | One federal assessment linked to a study project | 13 |
| [sampling/9.csv](sampling/9.csv) | Alberta industrial or infrastructure project first listed after March 14, 2025, one row per candidate | 11 |
| [sampling/10.csv](sampling/10.csv) | Electricity project in Ontario, Saskatchewan or Manitoba, one row per candidate | 42 |
| [sampling/11.csv](sampling/11.csv) | Completed Alberta project, one row per candidate | 160 |
| [sampling/12.csv](sampling/12.csv) | Cancelled Alberta project, one row per candidate | 37 |

## Where the data came from

Every source below was retrieved on December 17, 2026. The [manifest](../../sources/manifest.csv) records each file with its size and SHA-256.

| Tables | Publisher and source | Script |
| --- | --- | --- |
| alberta | Government of Alberta, Major Projects: [monthly history](<https://majorprojects.alberta.ca/api/ProjectHistory>), [11-year file](<https://majorprojects.alberta.ca/api/MajorProjects?years=11>), [10-year file](<https://majorprojects.alberta.ca/api/MajorProjects?years=10>) and the stage log on each project page | [extract_alberta.py](../../analysis/extract_alberta.py) |
| auc | Alberta Utilities Commission: [decisions index](<https://www.auc.ab.ca/wp-admin/admin-ajax.php?action=wp_ajax_ninja_tables_public_action&table_id=6256&target_action=get-all-data>), [notices index](<https://www.auc.ab.ca/wp-admin/admin-ajax.php?action=wp_ajax_ninja_tables_public_action&table_id=6258&target_action=get-all-data>), [current applications](<https://www.auc.ab.ca/wp-admin/admin-ajax.php?action=wp_ajax_ninja_tables_public_action&table_id=6266&target_action=get-all-data>) and the documents linked in each table | [extract_auc.py](../../analysis/extract_auc.py) |
| auc/matches.csv | The Alberta registry, joined by the [match decisions](../../sources/auc/match-review.csv) | [extract_links.py](../../analysis/extract_links.py) |
| mine/exchange.csv | Bank of Canada: [series FXAUSDCAD](<https://www.bankofcanada.ca/valet/observations/FXAUSDCAD/json?start_date=2017-01-01&end_date=2025-12-31>) | [extract_mine.py](../../analysis/extract_mine.py) |
| mine/reconciliation.csv | Socio-economic projections filed for the Mary River review, table II-7, [passage H018](../../research/evidence/H-00.md#h018) | [extract_mine.py](../../analysis/extract_mine.py) |
| national/mpistock.csv and national/mpipairs.csv | Natural Resources Canada, Major Projects Inventory 2025: [English workbook](<https://ftp.maps.canada.ca/pub/nrcan_rncan/Natural-resources_Ressources-naturelles/major_projects_inventory/MPI_2025_Active_Projects_en.xlsx>) and [French workbook](<https://ftp.maps.canada.ca/pub/nrcan_rncan/Natural-resources_Ressources-naturelles/major_projects_inventory/MPI_2025_Active_Projects_fr.xlsx>) | [extract_national.py](../../analysis/extract_national.py) |
| national/prices.csv | Statistics Canada: [table 18-10-0005](<https://www150.statcan.gc.ca/n1/tbl/csv/18100005-eng.zip>) and [table 36-10-0130](<https://www150.statcan.gc.ca/n1/tbl/csv/36100130-eng.zip>) | [extract_national.py](../../analysis/extract_national.py) |
| registry/iaac.csv and registry/iaac-named.csv | Impact Assessment Agency of Canada: [assessment inventory](<https://maps-cartes.services.geo.ca/server_serveur/rest/services/IAAC/assessment_inventory_en/MapServer?f=pjson>) | [extract_registries.py](../../analysis/extract_registries.py) |
| registry/bc.csv | Government of British Columbia: [Major Projects Inventory](<https://catalogue.data.gov.bc.ca/api/3/action/package_show?id=major-projects-inventory-economic-points>), December 2024 edition | [extract_registries.py](../../analysis/extract_registries.py) |
| sampling | The Alberta registry for slots 9, 11 and 12 and the national inventory for slot 10 | [sampling.py](../../analysis/sampling.py) |

The original downloads are not in this repository because their terms differ. The [source register](../../sources/README.md) explains how to get them.

## Before you use them

- Do not edit these tables. To correct one, change its script or source and run the extraction again.
- The registries cover different projects and count different things. Do not add them together.
- Many tables repeat the same projects under several groupings or cost cuts. The dictionary marks these.
- Cost cuts are strict. A project at exactly CAD 100 million is not above it.
- Read proceeding and decision numbers as text.
- Older Alberta listings have no project ID, so the study follows projects from 2017 on.
- A completed or terminated federal assessment does not mean that the project was built or cancelled.

## Check them

Run this from the study directory. It checks every column and total and confirms that this guide and the summary are current.

~~~sh
python -B analysis/input_guide.py --check
~~~

Leave out `--check` to write the summary again.
