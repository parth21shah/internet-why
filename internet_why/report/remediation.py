from __future__ import annotations

from internet_why.analysis.causes import CAUSE_DNS_DELAY, CAUSE_ISP_CONGESTION, CAUSE_LOCAL_ISSUE, CAUSE_ROUTING
from internet_why.models import CauseScore


def next_steps_from_causes(causes: list[CauseScore]) -> list[str]:
    if not causes:
        return ["Re-run diagnostics in 5-10 minutes."]

    top = causes[0].name

    if top == CAUSE_DNS_DELAY:
        return [
            "Switch DNS resolver (for example 1.1.1.1 or 8.8.8.8) and re-test.",
            "Flush DNS cache and re-run diagnostics.",
            "Check router DNS forwarding settings.",
        ]

    if top == CAUSE_LOCAL_ISSUE:
        return [
            "Test with a wired connection.",
            "Restart router/modem and re-run diagnostics.",
            "Reduce local network load and check again.",
        ]

    if top == CAUSE_ROUTING:
        return [
            "Test another target/service to confirm route-specific issue.",
            "Try a VPN path and compare latency/loss.",
            "Share results with ISP support for route escalation.",
        ]

    if top == CAUSE_ISP_CONGESTION:
        return [
            "Re-test at a different time window.",
            "Check ISP status communications.",
            "Use --compare-last to confirm trend direction.",
        ]

    return ["Re-run diagnostics with --include-outages and compare results."]
