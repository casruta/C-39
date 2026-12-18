# Tool adoption pilots

These pilots are planned. Record results before promoting a registry entry to validated. Use official sources already reviewed in the adopting project and keep the source snapshot fixed during comparison.

| Pilot | Sample | Acceptance evidence |
| --- | --- | --- |
| Retrieval | Existing CPI and population tables plus an Alberta catalogue resource | Correct identifiers, units, status, dates, metadata and hashes; explicit handling of revisions and retrieval failures |
| Extraction | Reviewed financial cells across ruled, borderless, multi-page and scanned tables | Exact selected-cell agreement, correct signs, units and years, reconciled totals, saved source locations |
| Validation | Accepted fiscal CSV plus separate duplicate-key, missing-column, missing-denominator and wrong-status cases | Valid input passes; each malformed input fails explicitly; no silent record loss |
| Analysis | Existing headline calculation and a reviewed sensitivity example | Reproduced baseline, recorded assumptions, explainable flags and documented effects of alternatives |

## Results record

For each pilot, record the question, source hashes, reviewed expected results, versions, environment, configuration, command, exact-cell accuracy where applicable, metadata completeness, elapsed time, reviewer time and failures. Compare against the existing workflow on the same inputs. Mark unavailable measurements explicitly.

Record the adoption decision and its supported scope. Keep failed cases as evidence of limitations. Pin successful versions in the adopting project's environment and link the result from the registry.

## Sequence

1. Establish baseline results with the project's existing tools.
2. Pilot official retrieval and caching.
3. Pilot PDF extraction and dataframe validation independently.
4. Adopt tools with demonstrated benefit and record their scope.
5. Revisit optional extraction and statistical tools when a real task needs them.
