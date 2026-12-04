# M3 Rubric Evidence

This is a quick index from the M3 requirements to the supporting files and the
relevant sections of the final report.

## Specification

| Requirement | Repository evidence | Report |
|---|---|---|
| M2 acceptance criteria | Data pipeline: [`collision_pipeline.py`](collision_pipeline.py). Dashboard: [`src/dashboard.py`](src/dashboard.py). Analytics and filters: [`src/analytics.py`](src/analytics.py), [`src/db.py`](src/db.py). MCP tools and chat: [`src/mcp_server.py`](src/mcp_server.py), [`src/chat.py`](src/chat.py). | Section 2 |
| Correctness evidence | Automated checks under [`tests/`](tests); cleaned-data totals in [`eda.md`](eda.md); performance and conversational results under [`evaluation/`](evaluation). | Sections 2–4 |
| Specification changes | P95 is used instead of average latency because it captures slower interactive responses. The full-data query budget was tightened from 10 ms to 7 ms. | Section 5 |
| Unmet requirement | Conversational accuracy was 8/12 (66.7%), below the 80% target. | Sections 2, 4, and 7 |

## Tests and validation

| Requirement | Repository evidence | Report |
|---|---|---|
| Tests run in CI | [`.github/workflows/tests.yml`](.github/workflows/tests.yml) runs pytest on pushes and pull requests. Local and Colab runners: [`mac_ci.sh`](mac_ci.sh), [`colab_ci.sh`](colab_ci.sh). | Section 3 |
| Acceptance and edge-case tests | Pipeline tests: [`tests/test_collision_pipeline.py`](tests/test_collision_pipeline.py). Filters, analytics, and MCP tests: [`tests/test_backend.py`](tests/test_backend.py). Empty-result dashboard test: [`tests/test_dashboard.py`](tests/test_dashboard.py). Current result: 31 passing tests. | Section 3 |
| Input-data checks | Exact schema, types, dates, times, missing values, coordinate and year ranges, casualty totals, and duplicate records are checked in [`collision_pipeline.py`](collision_pipeline.py). There are no joins because the pipeline uses one source table. | Section 3 |

## Scaling

| Requirement | Repository evidence | Report |
|---|---|---|
| Scaling with data size | [`evaluation/benchmark_filter_latency.py`](evaluation/benchmark_filter_latency.py) measures simple and compound analytics queries at 25%, 50%, 75%, and 100% of the data. Results: [`evaluation/filter_latency_summary.md`](evaluation/filter_latency_summary.md). Plot: [`evaluation/filter_latency_trends.png`](evaluation/filter_latency_trends.png). | Section 4 |
| Realistic scale | The largest run uses all 239,588 collision records. MCP measurements use the full DuckDB database. | Section 4 |
| Performance budgets | Budget comparison: [`evaluation/latency_budget_summary.md`](evaluation/latency_budget_summary.md). Direct and MCP measurements: [`evaluation/mcp_latency_summary.md`](evaluation/mcp_latency_summary.md). Full-data query P95: 6.366 ms against a 7 ms budget. MCP overhead P95: 2.176 ms against a 3 ms budget. | Sections 2 and 4 |

## Code and repository

| Requirement | Repository evidence | Report |
|---|---|---|
| Installation and usage | [`README.md`](README.md) covers macOS and Windows setup, tests, dashboard and chat startup, evaluation, data rebuilding, and troubleshooting. | Sections 1 and 5 |
| Pinned environment | Exact dependency versions are listed in [`requirements.txt`](requirements.txt). | Section 5 |
| Code organization | Pipeline, database access, analytics, dashboard, chat, and MCP are separate modules. Tests and evaluation scripts are grouped by purpose. | Sections 1 and 5 |
| Reproducibility | The repository includes processed Parquet and DuckDB files, the compressed source data, rebuilding instructions, tests, and benchmark scripts. | Sections 3–5 |

## Final report

| Requirement | Evidence in [`report.pdf`](report.pdf) |
|---|---|
| About two pages | The report is two pages. |
| Correctness evidence | Sections 2–4 summarize acceptance results, representative tests, data totals, and measured performance. |
| Trade-offs | Section 5 discusses DuckDB and Parquet, the shared analytics backend, local deployment, and separating MCP overhead from LLM inference. |
| Limitations | Section 7 covers hotspot interpretation and conversational accuracy. |
| Why the project is complete | Section 7 connects completion to validated ingestion, automated tests, reproducible setup, and performance measurements. |

## Agent-use log

| Requirement | Repository evidence | Report |
|---|---|---|
| Tools and their purpose | [`AGENT_USE.md`](AGENT_USE.md) gives an example on how Codex supported development and testing and how Qwen3 handled natural-language MCP queries. Supporting logs: [`evaluation/agent2.log`](evaluation/agent2.log), [`evaluation/agent.log`](evaluation/agent.log). | Section 6 |
| Example of an agent error | Qwen3 returned correct totals but incorrectly referred to South Carolina. Manual review found the unsupported statement because the numerical grader only checked the required values. | Section 6 |
