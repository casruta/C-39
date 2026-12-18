## Data analysis

Follow [the data analysis harness](docs/data-analysis-harness.md) for evidence,
presentation, writing and review. Apply the [public records guide](docs/PUBLIC_RECORDS.md). Before research, follow
[tool selection](docs/TOOL_SELECTION.md). Use the project-specific scope, source paths,
build commands and review requirements documented in this repository.
Create figures in Python by default, including during exploration. Use the Velocity White Papers theme for every graphic. Align bar values below categories or in a right-hand column.
Keep validated chart inputs in a dedicated folder separate from raw sources.
Use the root README as the report for analyses published on GitHub. Follow the
[data report standard](docs/PLAIN_LANGUAGE.md#data-report-structure) and run
`python -B docs/tools/check_structure.py README.md` before publishing. Apply the
[data visualization style guide](docs/DATA_VISUALIZATION_STYLE.md) to final charts.

## Research protocol

Follow the project protocol in protocol/ and the approved design in protocol/research-plan.md. Use specialized Codex agents for concurrent source collection and independent agents for verification and isolated reader tests following docs/AGENT_WORKFLOW.md. Keep reviewers separate from authors and preserve the original replies. Do not alter the pinned harness. Each assigned contributor owns only their folder. The coordinator integrates accepted work.

Treat federal and provincial registries as separate frames. Never code an unsearched file as unopposed. Require evidence for the step from an order to a business decision and again for the step to Canadian value added. Keep support, constitutional rights and requests for relief distinct. Make missing evidence explicit. Never infer a causal effect from capital totals. Work in Canadian English, and preserve original French passages.

Source files live in sources/ and data/. Run python -B analysis/build.py and python -B analysis/verify.py from this directory. Apply the adoption guide and local validation for records outside federal and Alberta publisher scope. Recheck reviewed files before accepting a new release. Do not publish restricted documents or personal data.
