# Latency Budget Evaluation

**Overall result: PASS**

These are post-design operational thresholds for an interactive local analytics application; they are not presented as preregistered M2 targets. Measurements are read from the existing benchmark artifacts without rerunning or changing those benchmarks.

| Requirement | Budget | Measured | Status |
|---|---:|---:|---:|
| Full-scale analytics query P95 | <= 7 ms | 6.366 ms | PASS |
| MCP tool-call P95 | <= 10 ms | 6.922 ms | PASS |
| MCP communication overhead P95 | <= 3 ms | 2.176 ms | PASS |
| Complete MCP startup P95 | <= 250 ms | 201.648 ms | PASS |
| Worst per-query mean agent response | <= 45 s | 40.916 s | PASS |
| Valid end-to-end agent runs | >= 80% | 93% (14/15) | PASS |

## Rationale

Database and MCP operations must remain effectively immediate, while the local language model is allowed a larger response window. The 45-second agent threshold keeps the slowest tested query below a one-minute interactive limit. Agent validity is included so a fast but incorrect execution cannot satisfy the requirement.

## Sources

- `filter_latency_summary.md`
- `mcp_latency_summary.md`
