# M3 Grading Evidence

## Rubric mapping

| Criterion | Evidence |
|---|---|
| **1. Meets the specification** | The data pipeline is implemented in [`collision_pipeline.py`](collision_pipeline.py); the dashboard in [`src/dashboard.py`](src/dashboard.py); and the MCP interface in [`src/mcp_server.py`](src/mcp_server.py). Data totals and cleaning decisions are recorded in [`eda.md`](eda.md). Conversational evaluation is reported in [`evaluation/conversational_accuracy_summary.md`](evaluation/conversational_accuracy_summary.md). |
| **2. Tests and validation** | [`tests/test_collision_pipeline.py`](tests/test_collision_pipeline.py) checks schema, missing values, types, ranges, duplicates, transformations, and persistence. [`tests/test_backend.py`](tests/test_backend.py) checks filters, aggregations, edge cases, and MCP delegation. [`tests/test_dashboard.py`](tests/test_dashboard.py) verifies the zero-result warning and that metrics and chart queries do not run afterward. All 31 tests pass. [GitHub Actions](.github/workflows/tests.yml) installs the pinned environment and runs pytest automatically on every push and pull request. [`mac_ci.sh`](mac_ci.sh) and [`colab_ci.sh`](colab_ci.sh) provide reproducible local and Colab test runners. |
| **3. Scaling** | [`evaluation/filter_latency_summary.md`](evaluation/filter_latency_summary.md) measures representative queries at 25%, 50%, 75%, and 100% of 239,588 rows. [`evaluation/latency_budget_summary.md`](evaluation/latency_budget_summary.md) compares the results with explicit budgets. Full-scale query P95 is 6.366 ms against a 7 ms budget. [`evaluation/mcp_latency_summary.md`](evaluation/mcp_latency_summary.md) separately measures direct queries, MCP calls, overhead, startup, and end-to-end agent latency. Running [`colab_ci.sh`](colab_ci.sh) with `--nfr` rebuilds the scaling snapshots and generates the latency and conversational-evaluation artifacts. |
| **4. Code and repository** | [`README.md`](README.md) documents macOS, Windows, and Colab setup; tests; dashboard and chat execution; evaluation; database access; and data rebuilding. [`requirements.txt`](requirements.txt) pins the environment. The code is separated into pipeline, database, analytics, dashboard, chat, and MCP modules. |
| **5. Final report** | The final approximately two-page M3 report is still pending. It will summarize correctness evidence, trade-offs, limitations, specification changes, and why the project is complete. |
| **6. Agent-use log** | [`AGENT_USE.md`](AGENT_USE.md) explains which agents and tools were used, why they were used, and one detected agent mistake. [`evaluation/agent.log`](evaluation/agent.log) and [`evaluation/agent2.log`](evaluation/agent2.log) provide the underlying audit trails. |

## M2 acceptance criteria

| Requirement | Result | Evidence |
|---|---|---|
| Reproducible data pipeline | Met | 239,588 records, 57 output columns, validated Parquet and DuckDB outputs; see [`eda.md`](eda.md). |
| Interactive analytics dashboard | Met | Totals, temporal trends, severity, hotspots, and filters share the analytics backend. The zero-result behavior is covered by [`tests/test_dashboard.py`](tests/test_dashboard.py); see [`src/dashboard.py`](src/dashboard.py). |
| MCP conversational interface | Met | Five analytics tools are exposed through MCP; see [`src/mcp_server.py`](src/mcp_server.py). |
| Response-latency evaluation | Met | Four realistic data sizes and ten representative query cases; see [`evaluation/filter_latency_summary.md`](evaluation/filter_latency_summary.md). |
| MCP-overhead evaluation | Met | Direct and MCP P50/P95 measurements exclude LLM inference; see [`evaluation/mcp_latency_summary.md`](evaluation/mcp_latency_summary.md). |
| Conversational-accuracy evaluation | Met | Direct, paraphrased, and compound prompts are graded against backend ground truth; see [`evaluation/conversational_accuracy_summary.md`](evaluation/conversational_accuracy_summary.md). |

## CI and reproducibility

- [GitHub Actions](.github/workflows/tests.yml) is the automated CI check. It
  runs on pushes and pull requests, installs Python 3.11 and the pinned
  requirements, and runs the complete pytest suite.
- [`mac_ci.sh`](mac_ci.sh) is the macOS entry point. It confirms the operating
  system and delegates to the shared runner so the same commands are used on
  macOS and Colab.
- [`colab_ci.sh`](colab_ci.sh) creates or validates the Python environment,
  installs the pinned dependencies, and runs all tests. With `--nfr`, it also
  rebuilds the data-size snapshots, runs the filter-scaling benchmark, measures
  direct and MCP latency, runs the conversational-accuracy evaluation, checks
  Ollama accelerator use, and verifies that the expected reports, plots, and
  agent log were created.
- The exact commands for tests-only and full NFR runs are documented in
  [`README.md`](README.md#ci-and-evaluation).

## Specification changes and limitations

- Query latency is evaluated primarily with P95 rather than only an average,
  because tail latency better represents interactive responsiveness.
- A 7 ms full-scale P95 target was added after M2 as a post-design operational
  budget; it is not presented as a preregistered target.
- Conversational evaluation found 8 of 12 answers fully correct. M2 required
  measuring accuracy and identifying weaknesses, but did not set a minimum
  accuracy threshold.
- Hotspots show historical collision frequency, not exposure-adjusted risk.
