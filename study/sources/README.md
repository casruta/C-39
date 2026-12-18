# Source register and preservation

**3,505 references resolved to 1,406 distinct byte streams in this edition.** The count combines 465 inventory, regulatory, financial and legislative file records with 3,040 passage-level case entries. Many URLs and hashes recur. Multiple quotations, translated editions and archived copies cannot be treated as independent confirmation.

## Find the evidence

- Start with a [project](../research/cases/README.md) or [case passage](../research/evidence/README.md). Each code leads to an original title, publisher, date, locator, short extract, retrieval date and digest prefix. The [passage register](../results/cases/sources.csv) contains the full SHA-256 values. A blank publication date remains unknown.
- Use the [registry and legislation manifest](manifest.csv) to locate the original series. It records collection, coding jurisdiction, URL, retrieval date, size and digest. [Edition names](editions.csv) connect the identifier to its local file extension and length. Collection codes identify the source office or type. They do not establish legal jurisdiction over a project.
- The [Alberta decision index](../data/inputs/auc/documents.csv), [title screen](../data/inputs/auc/titles.csv), [notices](../data/inputs/auc/notices.csv) and [cost order clauses](../data/inputs/auc/orders.csv) preserve a separate unit of analysis. Use the initial proceeding ID to join a decision to its review history. An order URL can repeat for different beneficiaries.
- [Search limitations](../results/cases/searches.csv) give terms, channels, language or scope where known, what the search recovered and unresolved gaps. The [court exclusion check](../review/consultation/boundary-searches.csv) is a query log. Search responses are discovery aids. The retained judgments support the legal analysis.

## Evidence collections

| Code | Main contents |
| --- | --- |
| A | Federal and provincial litigation, consultation, routes and supporting records |
| B | Five mine reviews, regulator decisions, filing histories and later records |
| C | Quebec, Nova Scotia and Ontario industrial, waste and siting files |
| D | Pipeline, LNG and oil sands cases and actor statements |
| E | Pipeline operations, prices, proponent accounts and public finance |
| F | Additional projects selected for comparison |
| G and H | Northern Gateway economic scenarios and Mary River table extracts |
| I and J | Ownership, hydroelectricity and electricity transmission |
| K | Mine feasibility and tax reconstructions |
| L and M | Supplementary legal, fiscal and participant checks. Original second-packet J201–J234 citations in its supplement are M201–M234 here, to keep electricity identifiers unique. The frozen packet remains unchanged. |
| N | Earlier project records and hourly generation checks in Alberta |
| Q | Consultation judgments, dispositions, scope and exclusions |
| R | French BAPE labour submissions and qualifications. The Grassy Mountain supplement uses B813. |

Citations preserve the original language. English summaries of French submissions are the study’s interpretations. French and English federal workbooks were matched by identifier. The materials do not constitute a complete bilingual search of all jurisdictions or a translation of every submission. A source may report the position of another party. Consult the locator before deciding whose view it records.

## What the portable edition includes

The Git history contains derived tables, link registers, brief extracts and checksums. The collection used to verify them occupies about 2.2 GB locally in the ignored sources/local directory. It includes government and third-party works with different terms, large binary records and submissions that can contain contacts. The portable repository does not redistribute that collection. The primary sources remain with their publishers. Some pages change without a stable revision number, require a browser session, return an access page or disappear. A URL by itself does not prove an archived copy was recovered.

On the study computer the [receipt checker](../analysis/receipts.py) verified the byte lengths and full hashes for all 3,505 references. It passed the harness validator for the 1,374 records coded CA or AB, and checked the broader collection against the project schema. The standalone register produced by the checker is local to the verified files. A separate download into an empty directory reproduced the 2024 national inventory page and the B199 economic filing exactly. This two-file test does not guarantee future availability of every URL.

The [retrieval instructions](retrieval.json) specify public requests that require more than a simple GET. There are no saved credentials in the repository. Keep pinned inputs immutable. A newer edition with different bytes requires a new source entry and reconciliation. Do not silently overwrite a file that has already been cited. See [reproduction](../REPRODUCE.md) for commands.

## Rights and attribution

Retain the publisher’s terms and attribution for each original. No government approval of this analysis is implied. The source of the materials https://majorprojects.alberta.ca/. The use of these materials by the Canadian major projects study is done without any affiliation with or endorsement by the Government of Alberta. Reliance upon the Canadian major projects study’s use of these materials is at the risk of the end user.

The [harness provenance](../protocol/harness.md) identifies the pinned adoption bundle. Inter and JetBrains Mono are distributed with their licence texts in the analysis/fonts directory. Reuse of the analytical work does not grant additional rights in underlying works.
