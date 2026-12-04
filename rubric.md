# M3 Rubric Evidence

This file maps each M3 rubric expectation to the relevant repository evidence
and to the section where it is discussed in the final report.

## It does what the specification says

| Expected | How it is included | How it is addressed in the report |
|---|---|---|
| Meet each acceptance criterion from the M2 specification. | The reproducible data pipeline is implemented in [`collision_pipeline.py`](collision_pipeline.py). The dashboard is in [`src/dashboard.py`](src/dashboard.py). Shared analytics and filtering are in [`src/analytics.py`](src/analytics.py) and [`src/db.py`](src/db.py). Six MCP tools are exposed in [`src/mcp_server.py`](src/mcp_server.py), and the local conversational interface is in [`src/chat.py`](src/chat.py). | Section 2 lists each functional and non-functional acceptance criterion and its result. |
| Show how each criterion was checked using a test, number, or plot. | Pipeline, backend, MCP, and dashboard checks are in [`tests/`](tests). Data totals and cleaning results are in [`eda.md`](eda.md). Scaling and latency results are in [`evaluation/filter_latency_summary.md`](evaluation/filter_latency_summary.md), [`evaluation/mcp_latency_summary.md`](evaluation/mcp_latency_summary.md), and their plots. Conversational results are in [`evaluation/conversational_accuracy_summary.md`](evaluation/conversational_accuracy_summary.md). | Sections 2–4 give acceptance results, representative tests, dataset totals, and measured performance. |
| List specification changes and explain why they were made. | P95 is used for query latency because it represents slower interactive responses better than an average. The full-scale query budget began at 10 ms and was tightened to 7 ms; the measured P95 was 6.366 ms. | Section 5 explains the use of explicit performance thresholds and the decision to measure MCP overhead separately from LLM inference. |
| State unmet criteria honestly. | The conversational evaluation reports 8 of 12 fully correct responses, or 66.7%, below the stated 80% target. | Sections 2, 4, and 7 identify the failed conversational target and discuss it as a limitation. |

## Tests and validation

| Expected | How it is included | How it is addressed in the report |
|---|---|---|
| Tests run in CI and pass. | [`.github/workflows/tests.yml`](.github/workflows/tests.yml) installs the pinned environment and runs pytest on pushes and pull requests. The repository currently has 31 passing tests. [`mac_ci.sh`](mac_ci.sh) and [`colab_ci.sh`](colab_ci.sh) provide local and Colab runners. | Section 3 states that 31 tests pass and that GitHub Actions runs pytest. |
| Tests check acceptance criteria and edge cases, not only whether code executes. | [`tests/test_collision_pipeline.py`](tests/test_collision_pipeline.py) checks ingestion, transformations, validation failures, and repeatable persistence. [`tests/test_backend.py`](tests/test_backend.py) checks filters, totals, groupings, hotspots, empty results, invalid arguments, and MCP delegation. [`tests/test_dashboard.py`](tests/test_dashboard.py) checks the zero-result dashboard path. | Section 3 includes representative test inputs and expected results for schema errors, malformed values, missing values, invalid filters, combined filters, persistence, hotspots, and an empty dashboard result. |
| Validate input types, ranges, missing values, and joins. | [`collision_pipeline.py`](collision_pipeline.py) validates the exact schema, numeric and boolean conversion, dates, times, year and coordinate ranges, casualty totals, duplicates, and missing values. The project uses one source table and performs no joins, so join validation is not applicable. | Section 3 summarizes the input checks, missing-value treatment, ranges, casualty validation, and duplicate handling. |

## Scaling

| Expected | How it is included | How it is addressed in the report |
|---|---|---|
| Measure how the main analytical steps scale with data size. | [`evaluation/benchmark_filter_latency.py`](evaluation/benchmark_filter_latency.py) measures five analytics operations with simple and compound filters at 25%, 50%, 75%, and 100% of the dataset. Results and the scaling plot are in [`evaluation/filter_latency_summary.md`](evaluation/filter_latency_summary.md) and [`evaluation/filter_latency_trends.png`](evaluation/filter_latency_trends.png). | Section 4 reports the four dataset sizes and the worst query P95 at each size. |
| Measure at a realistic size. | The largest benchmark uses all 239,588 collision records. MCP measurements use the complete DuckDB database. | Section 4 identifies 239,588 rows as the full-scale measurement. |
| Compare the result with a performance budget and explain failures. | [`evaluation/latency_budget_summary.md`](evaluation/latency_budget_summary.md) compares measured analytics, MCP, startup, and agent results with their budgets. The analytics and MCP budgets pass. The separate conversational-accuracy target does not pass and is reported as a limitation. | Sections 2 and 4 report the budgets, measurements, and conversational-accuracy failure. |

## Code and repository

| Expected | How it is included | How it is addressed in the report |
|---|---|---|
| Explain what the project is and how to install and run it. | [`README.md`](README.md) documents macOS and Windows setup, tests, dashboard and chat startup, evaluation, analytics usage, MCP inspection, data rebuilding, and troubleshooting. | Sections 1 and 5 summarize the system and state that setup instructions and reproducible evaluation scripts are included. |
| Pin the environment. | [`requirements.txt`](requirements.txt) pins every Python dependency to an exact version. | Section 5 refers to reproducible setup; the exact package versions remain in the repository. |
| Organize code into understandable functions or modules. | Responsibilities are separated into pipeline, database, analytics, dashboard, chat, and MCP modules. Tests and evaluation scripts are also separated by purpose. | Sections 1 and 5 describe the system components and shared-backend design. |
| Make the project reproducible by another person. | The processed DuckDB and Parquet files are included. The compressed source, rebuilding command, test commands, and evaluation commands are documented in [`README.md`](README.md). | Sections 3–5 describe automated tests, reproducible benchmarks, processed data, and setup instructions. |

## Report

| Expected | How it is included |
|---|---|
| Keep the report to about two pages. | [`report.pdf`](report.pdf) is two pages. |
| Give evidence that the result is correct. | Sections 2–4 include acceptance results, representative tests, data totals, scaling measurements, MCP overhead, and conversational accuracy. |
| Explain the main trade-offs. | Section 5 discusses DuckDB and Parquet, the shared analytics backend, local deployment, P95 latency, and separating MCP overhead from LLM inference. |
| State limitations. | Section 7 states that hotspots are not traffic-adjusted risk and that conversational accuracy is limited by the local model. |
| Explain why the project is complete. | Section 7 connects completion to validated ingestion, automated tests, reproducible setup, and measured performance while acknowledging the failed conversational target. |

## Agent-use log

| Expected | How it is included | How it is addressed in the report |
|---|---|---|
| Identify which tools were used and what they were used for. | [`AGENT_USE.md`](AGENT_USE.md) describes Codex as a development, review, testing, and benchmarking assistant and Qwen3 as the local model that selects MCP tools and explains results. Supporting traces are in [`evaluation/agent2.log`](evaluation/agent2.log) and [`evaluation/agent.log`](evaluation/agent.log). | Section 6 summarizes how Codex and Qwen3 were used. |
| Include at least one case where an agent was wrong and explain how it was found. | [`AGENT_USE.md`](AGENT_USE.md) records a Qwen3 response that returned correct totals but incorrectly referred to South Carolina. Manual review of [`evaluation/agent.log`](evaluation/agent.log) found the error because the numerical grader checked required values but not the unsupported geographic statement. | Section 6 describes the error and how manual log review detected it. |
