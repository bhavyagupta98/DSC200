import argparse
import os
import uuid
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_FILTER_REPORT = PROJECT_ROOT / "evaluation" / "filter_latency_summary.md"
DEFAULT_MCP_REPORT = PROJECT_ROOT / "evaluation" / "mcp_latency_summary.md"
DEFAULT_OUTPUT = PROJECT_ROOT / "evaluation" / "latency_budget_summary.md"

BUDGETS = {
    "full_scale_query_p95_ms": 7.0,
    "mcp_query_p95_ms": 10.0,
    "mcp_overhead_p95_ms": 3.0,
    "mcp_startup_p95_ms": 250.0,
    "agent_mean_response_ms": 45_000.0,
    "minimum_valid_agent_rate": 0.80,
}


def table_cells(line):
    if not line.lstrip().startswith("|"):
        return []
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def section(text, heading, next_heading=None):
    try:
        start = text.index(heading) + len(heading)
    except ValueError as error:
        raise ValueError(f"Missing report section: {heading}") from error
    if next_heading is None:
        return text[start:]
    end = text.find(next_heading, start)
    return text[start:] if end == -1 else text[start:end]


def numeric_rows(text, expected_cells):
    rows = []
    for line in text.splitlines():
        cells = table_cells(line)
        if len(cells) != expected_cells:
            continue
        try:
            numeric = [float(value) for value in cells[1:]]
        except ValueError:
            continue
        rows.append((cells[0], numeric))
    return rows


def read_measurements(filter_report, mcp_report):
    filter_text = filter_report.read_text(encoding="utf-8")
    mcp_text = mcp_report.read_text(encoding="utf-8")

    full_scale_p95 = []
    for line in filter_text.splitlines():
        cells = table_cells(line)
        if len(cells) == 6 and cells[0] == "100%":
            full_scale_p95.append(float(cells[4]))
    if not full_scale_p95:
        raise ValueError("No 100% scale measurements found in filter report")

    protocol_text = section(mcp_text, "# MCP Communication Latency", "## MCP Startup")
    protocol_rows = numeric_rows(protocol_text, 7)
    if not protocol_rows:
        raise ValueError("No MCP protocol measurements found")

    startup_text = section(mcp_text, "## MCP Startup", "## End-to-End Agent Latency")
    startup_rows = dict(numeric_rows(startup_text, 3))
    if "Complete startup session" not in startup_rows:
        raise ValueError("Complete MCP startup measurement not found")

    agent_text = section(mcp_text, "## End-to-End Agent Latency")
    agent_rows = []
    for line in agent_text.splitlines():
        cells = table_cells(line)
        if len(cells) != 8 or "/" not in cells[1]:
            continue
        try:
            valid, runs = (int(value) for value in cells[1].split("/", 1))
            total_ms = float(cells[7])
        except ValueError:
            continue
        agent_rows.append((valid, runs, total_ms))
    if not agent_rows:
        raise ValueError("No end-to-end agent measurements found")

    valid_runs = sum(row[0] for row in agent_rows)
    total_runs = sum(row[1] for row in agent_rows)
    return {
        "full_scale_query_p95_ms": max(full_scale_p95),
        "mcp_query_p95_ms": max(row[1][3] for row in protocol_rows),
        "mcp_overhead_p95_ms": max(row[1][5] for row in protocol_rows),
        "mcp_startup_p95_ms": startup_rows["Complete startup session"][1],
        "agent_mean_response_ms": max(row[2] for row in agent_rows),
        "valid_agent_rate": valid_runs / total_runs,
        "valid_agent_runs": valid_runs,
        "total_agent_runs": total_runs,
    }


def evaluate(measurements):
    return [
        (
            "Full-scale analytics query P95",
            f"<= {BUDGETS['full_scale_query_p95_ms']:.0f} ms",
            f"{measurements['full_scale_query_p95_ms']:.3f} ms",
            measurements["full_scale_query_p95_ms"]
            <= BUDGETS["full_scale_query_p95_ms"],
        ),
        (
            "MCP tool-call P95",
            f"<= {BUDGETS['mcp_query_p95_ms']:.0f} ms",
            f"{measurements['mcp_query_p95_ms']:.3f} ms",
            measurements["mcp_query_p95_ms"] <= BUDGETS["mcp_query_p95_ms"],
        ),
        (
            "MCP communication overhead P95",
            f"<= {BUDGETS['mcp_overhead_p95_ms']:.0f} ms",
            f"{measurements['mcp_overhead_p95_ms']:.3f} ms",
            measurements["mcp_overhead_p95_ms"]
            <= BUDGETS["mcp_overhead_p95_ms"],
        ),
        (
            "Complete MCP startup P95",
            f"<= {BUDGETS['mcp_startup_p95_ms']:.0f} ms",
            f"{measurements['mcp_startup_p95_ms']:.3f} ms",
            measurements["mcp_startup_p95_ms"]
            <= BUDGETS["mcp_startup_p95_ms"],
        ),
        (
            "Worst per-query mean agent response",
            f"<= {BUDGETS['agent_mean_response_ms'] / 1000:.0f} s",
            f"{measurements['agent_mean_response_ms'] / 1000:.3f} s",
            measurements["agent_mean_response_ms"]
            <= BUDGETS["agent_mean_response_ms"],
        ),
        (
            "Valid end-to-end agent runs",
            f">= {BUDGETS['minimum_valid_agent_rate']:.0%}",
            (
                f"{measurements['valid_agent_rate']:.0%} "
                f"({measurements['valid_agent_runs']}/"
                f"{measurements['total_agent_runs']})"
            ),
            measurements["valid_agent_rate"]
            >= BUDGETS["minimum_valid_agent_rate"],
        ),
    ]


def write_report(results, output_path, filter_report, mcp_report):
    output_path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = output_path.with_name(
        f".{output_path.name}.{uuid.uuid4().hex}.tmp"
    )
    overall_pass = all(result[3] for result in results)
    try:
        with temporary_path.open("w", encoding="utf-8") as output:
            output.write("# Latency Budget Evaluation\n\n")
            output.write(f"**Overall result: {'PASS' if overall_pass else 'FAIL'}**\n\n")
            output.write(
                "These are post-design operational thresholds for an interactive "
                "local analytics application; they are not presented as "
                "preregistered M2 targets. Measurements are read from the existing "
                "benchmark artifacts without rerunning or changing those benchmarks.\n\n"
            )
            output.write("| Requirement | Budget | Measured | Status |\n")
            output.write("|---|---:|---:|---:|\n")
            for name, budget, measured, passed in results:
                output.write(
                    f"| {name} | {budget} | {measured} | "
                    f"{'PASS' if passed else 'FAIL'} |\n"
                )
            output.write("\n## Rationale\n\n")
            output.write(
                "Database and MCP operations must remain effectively immediate, "
                "while the local language model is allowed a larger response window. "
                "The 45-second agent threshold keeps the slowest tested query below "
                "a one-minute interactive limit. Agent validity is included so a "
                "fast but incorrect execution cannot satisfy the requirement.\n\n"
            )
            output.write("## Sources\n\n")
            output.write(f"- `{filter_report.name}`\n")
            output.write(f"- `{mcp_report.name}`\n")
        os.replace(temporary_path, output_path)
    finally:
        if temporary_path.exists():
            temporary_path.unlink()
    return overall_pass


def parse_args():
    parser = argparse.ArgumentParser(
        description="Check existing latency reports against operational budgets"
    )
    parser.add_argument("--filter-report", type=Path, default=DEFAULT_FILTER_REPORT)
    parser.add_argument("--mcp-report", type=Path, default=DEFAULT_MCP_REPORT)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    return parser.parse_args()


def main():
    args = parse_args()
    measurements = read_measurements(args.filter_report, args.mcp_report)
    results = evaluate(measurements)
    passed = write_report(results, args.output, args.filter_report, args.mcp_report)
    print(f"Latency budget: {'PASS' if passed else 'FAIL'}")
    print(f"Report: {args.output}")
    raise SystemExit(0 if passed else 1)


if __name__ == "__main__":
    main()
