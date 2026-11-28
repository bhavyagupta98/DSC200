# How We Used AI Agents

This contains 2 types of agnet logs which we captured explicitly. Qwen3 is part of the application's mcp server's LLM, while Codex was 1 of the coding agent that we were using to develop, review and test the project. 

## Codex during development

We used Codex as a coding and review assistant. The conevrstaion started by supplying the design and brainstroming with the agent after which the agent inspected the repository, suggested checks, made small code changes after approval and review from us and ran tests and benchmarks so that we could verify the results and any regressions.

One example was the latency budget. The intial proposed full-scale query budget was 10 ms. We felt that this we could optimise it a bit further and asked codex to change it to 7 ms budget, then investigate the likely bottleneck if the requirement failed. Codex changed only the budget checker and reran the 100-repetition benchmark. The test still passed, with a full-scale P95 of 6.366 ms. It then profiled the slowest case and found that the compound collision-type query was closest to the limit. Most of its time was spent in DuckDB's sequential scan, string filtering and aggregation. The final ranking was negligible.

The prompt, commands, patches, results, and profiling steps from this exchange are recorded in the sanitized Codex log, [`evaluation/agent2.log`](evaluation/agent2.log).

## Qwen3 in the application (MCP servers LLM)

Qwen3 runs locally through Ollama. It translates a natural-language collision question into an MCP tool call and then explains the returned result. MCP limits the model to the analytics operations that we expose, and direct DuckDB queries provide the expected results used by our evaluator. The complete evaluation trace is stored in [`evaluation/agent.log`](evaluation/agent.log).

## A case where the agent was wrong

For a question about the 2022 totals, Qwen selected the correct tool and returned the correct collision, fatality, and injury counts. However, it then said that the figures represented South Carolina. The dataset actually covers the San Diego region.

We found this hallucination by manually reviewing [`evaluation/agent.log`](evaluation/agent.log). The numerical grader had marked the answer as passing because the required values were correct, even though the surrounding geographic claim was not. The potential improvements that can we implemented is to state explicitly in the agent instructions for MCP server that all analysis belongs to the San Diego region and to evaluate a larger local model, which may reduce or callout this explicitly in the chat response.

## How we checked agent-generated work

We reviewed changes before accepting them and verified them with Pytest, benchmarks, or direct database comparisons. The repository currently has 31 passing tests, and GitHub Actions runs the test suite on pushes and pull requests. These are couple of raw logs that we kept as supporting evidence of what the agents did and how their output was checked.
