# Editing the Bill C-39 essay

Edit [English](en.md) and [French](fr.md) in parallel, one Markdown block per matching line. The site uses the generated [article](../README.md) and [French translations](../../../translations/projects.fr.json). The [full report](../report.md) keeps all 17 case accounts. Its comparison with the narrative edition appears in the [review](../review/reading.md).

Each double-braced ID selects a [label](labels.csv), a [registered edition](../data/sources.csv), a [passage](../sources/passages.csv) and a [verification receipt](../verification/receipts.csv). [Supplementary passages](extra.csv) identify more precise evidence in the same editions, including the opposing position in paragraph 29 of the Coldwater filing. Parliamentary citations use the matching language of the [legislative records](../data/clean/legislation.csv). Citations use publication years. For example, both the municipal statements and the utility report for 2020 appeared in 2021.

From the site root, run these commands after editing.

```sh
python3 -B reports/projects/narrative/article.py --write
python3 -B reports/projects/sources/build.py
python3 -B docs/analysis/tools/check_openings.py reports/projects/README.md
python3 -B docs/analysis/tools/check_coherence.py en reports/projects/README.md
```

Read the openings, both drafts and the chart. Check every source in context. Review the [outline](outline.json) and the [coherence questions](resolutions.json) for each edition. From this directory, run the following to inspect both sets of prompts after rendering.

```sh
python3 -B article.py --prompts
```

If the prompts changed, use the standalone coherence command on each rendered draft before running the verification adapter. Follow the [independent review procedure](../../../docs/analysis/SEMANTIC_REVIEW.md). Record the reader and verifier findings and update the reviewed hashes only after both agree. Regeneration never grants approval. Run `npm run verify:projects`, `npm test` and `npm run build` from the site root. The checks compare IDs, documents, wordings and counts. They cannot independently judge causality or confirm that a remote publisher still hosts the same edition.
