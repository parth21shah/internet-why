from __future__ import annotations

import argparse
from typing import Sequence

from internet_why.analysis.rules import analyze
from internet_why.collectors.connectivity import has_basic_connectivity
from internet_why.collectors.dns import collect_dns_signals
from internet_why.collectors.latency import collect_latency_signals
from internet_why.collectors.outages import collect_outage_signals
from internet_why.collectors.route import collect_route_signal
from internet_why.doctor import run_doctor
from internet_why.history.compare import compare_with_last
from internet_why.history.retention import prune_history
from internet_why.history.store import append_history, load_recent
from internet_why.models import DiagnosticSnapshot, to_dict
from internet_why.report.json import render_json
from internet_why.report.remediation import next_steps_from_causes
from internet_why.report.text import render_text
from internet_why.timeouts import RuntimeBudget


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="internet-why", description="Explain likely causes of slow internet")
    parser.add_argument("--json", action="store_true", dest="as_json", help="Emit JSON output")
    parser.add_argument("--include-outages", action="store_true", help="Include external outage signals")
    parser.add_argument("--compare-last", action="store_true", help="Compare with previous run")
    parser.add_argument("--no-history", action="store_true", help="Disable history logging for this run")
    parser.add_argument("--redact", action="store_true", help="Redact sensitive fields")
    parser.add_argument("--no-color", action="store_true", help="Disable color output")
    parser.add_argument("--max-runtime", type=float, default=30.0, help="Maximum runtime budget in seconds")

    subparsers = parser.add_subparsers(dest="command")
    subparsers.add_parser("doctor", help="Run environment self-checks")
    return parser


def _run_diagnostics(args: argparse.Namespace) -> tuple[int, str]:
    budget = RuntimeBudget.start(args.max_runtime)
    warnings: list[str] = []

    compare_prev = None
    if args.compare_last and not args.no_history:
        recent = load_recent(1)
        compare_prev = recent[0] if recent else None

    online, error = has_basic_connectivity(timeout=1.5)
    if not online and error:
        warnings.append(f"Connectivity pre-check failed: {error}")

    if budget.expired():
        return 2, "Runtime budget expired before diagnostics started."

    latency = collect_latency_signals(count=4, timeout=min(1.5, max(0.2, budget.remaining)))
    if not any(item.samples_ms for item in latency):
        warnings.append("No successful latency probes.")

    if budget.expired():
        return 1, "Partial run: runtime budget reached after latency checks."

    dns = collect_dns_signals()
    if not any(item.success for item in dns):
        warnings.append("All DNS checks failed.")

    route = collect_route_signal(timeout=min(1.0, max(0.2, budget.remaining)))
    outages = collect_outage_signals(enabled=args.include_outages)

    analysis = analyze(
        latency=latency,
        dns=dns,
        route=route,
        outages=outages,
        offline_detected=not online,
    )
    steps = next_steps_from_causes(analysis.top_causes)

    snapshot = DiagnosticSnapshot.new(
        warnings=warnings,
        latency=latency,
        dns=dns,
        route=route,
        outages=outages,
        analysis=analysis,
        next_steps=steps,
    )

    compare_lines: list[str] | None = None
    snapshot_dict = to_dict(snapshot)
    if args.compare_last:
        compare_lines = compare_with_last(snapshot_dict, compare_prev)

    if not args.no_history:
        append_history(snapshot_dict)
        prune_history(days=7)

    if args.as_json:
        output = render_json(snapshot, compare=compare_lines)
    else:
        output = render_text(snapshot, redact=args.redact, compare_lines=compare_lines)

    return (1 if warnings else 0), output


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "doctor":
        code, lines = run_doctor()
        print("\n".join(lines))
        return code

    try:
        code, output = _run_diagnostics(args)
        print(output)
        return code
    except KeyboardInterrupt:
        print("Interrupted by user.")
        return 2
    except Exception as exc:  # noqa: BLE001
        print(f"Fatal error: {exc}")
        return 2
