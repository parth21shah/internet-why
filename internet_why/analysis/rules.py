from __future__ import annotations

from collections import defaultdict
from statistics import mean

from internet_why.analysis.causes import (
    CAUSE_DNS_DELAY,
    CAUSE_INCONCLUSIVE,
    CAUSE_ISP_CONGESTION,
    CAUSE_LOCAL_ISSUE,
    CAUSE_ROUTING,
)
from internet_why.analysis.scoring import score_to_percentage
from internet_why.models import AnalysisResult, CauseScore, DnsSignal, LatencySignal, OutageSignal, RouteSignal


def _latency_mean_ms(items: list[LatencySignal]) -> float:
    samples = [s for item in items if item.samples_ms for s in item.samples_ms]
    return mean(samples) if samples else 0.0


def _loss_mean_pct(items: list[LatencySignal]) -> float:
    succeeded = [item.packet_loss_pct for item in items if item.samples_ms]
    if succeeded:
        return mean(succeeded)
    values = [item.packet_loss_pct for item in items]
    return mean(values) if values else 0.0


def _dns_mean_ms(items: list[DnsSignal], resolver_prefix: str | None = None) -> float:
    values = [
        item.elapsed_ms
        for item in items
        if item.elapsed_ms is not None and (resolver_prefix is None or item.resolver.startswith(resolver_prefix))
    ]
    return mean(values) if values else 0.0


def analyze(
    latency: list[LatencySignal],
    dns: list[DnsSignal],
    route: RouteSignal,
    outages: list[OutageSignal],
    offline_detected: bool,
) -> AnalysisResult:
    scores: dict[str, float] = defaultdict(float)
    reasons: dict[str, list[str]] = defaultdict(list)

    latency_ms = _latency_mean_ms(latency)
    loss_pct = _loss_mean_pct(latency)
    dns_system_ms = _dns_mean_ms([d for d in dns if d.resolver == "system"])
    dns_public_ms = _dns_mean_ms([d for d in dns if d.resolver.endswith("doh")])

    if offline_detected:
        scores[CAUSE_LOCAL_ISSUE] += 4.0
        reasons[CAUSE_LOCAL_ISSUE].append("No external connectivity detected at startup.")

    if latency_ms >= 150 and loss_pct < 2:
        scores[CAUSE_ISP_CONGESTION] += 2.0
        reasons[CAUSE_ISP_CONGESTION].append(f"Average latency is high ({latency_ms:.0f} ms) with low loss.")
    elif latency_ms >= 220:
        scores[CAUSE_ISP_CONGESTION] += 1.4
        reasons[CAUSE_ISP_CONGESTION].append(f"Average latency is very high ({latency_ms:.0f} ms).")

    if loss_pct >= 2:
        scores[CAUSE_LOCAL_ISSUE] += 2.0
        reasons[CAUSE_LOCAL_ISSUE].append(f"Packet loss is elevated ({loss_pct:.1f}%).")
        if latency_ms >= 80:
            scores[CAUSE_LOCAL_ISSUE] += 0.8
            reasons[CAUSE_LOCAL_ISSUE].append("Loss and latency are both elevated.")

    if dns_system_ms >= 120 and (dns_public_ms == 0 or dns_system_ms > dns_public_ms * 1.8):
        scores[CAUSE_DNS_DELAY] += 3.0
        reasons[CAUSE_DNS_DELAY].append(
            f"System DNS appears slower ({dns_system_ms:.0f} ms) than public resolvers ({dns_public_ms:.0f} ms)."
        )

    if route.available and route.unstable:
        scores[CAUSE_ROUTING] += 2.5
        reasons[CAUSE_ROUTING].append(route.summary)

    if route.available and route.hop_estimate is not None and route.hop_estimate >= 14 and latency_ms >= 110:
        scores[CAUSE_ROUTING] += 1.0
        reasons[CAUSE_ROUTING].append(f"Estimated path is long ({route.hop_estimate} hops) with elevated latency.")

    if outages and any(item.status in {"minor", "major", "critical"} for item in outages):
        scores[CAUSE_ISP_CONGESTION] += 0.8
        reasons[CAUSE_ISP_CONGESTION].append("External outage feed indicates service degradation.")

    if not scores:
        return AnalysisResult(
            top_causes=[CauseScore(CAUSE_INCONCLUSIVE, 0.0, ["No strong diagnostic signal found."])],
            most_likely=None,
            inconclusive=True,
            confidence_pct=0,
            notes=["Try a second run in a few minutes for better confidence."],
        )

    ranked = sorted(scores.items(), key=lambda pair: pair[1], reverse=True)
    top = [CauseScore(name, score, reasons[name]) for name, score in ranked[:3]]

    top_score = top[0].score
    total_score = sum(item.score for item in top)
    confidence_pct = score_to_percentage(top_score, total_score)

    inconclusive = confidence_pct < 55
    if len(top) >= 2 and (top[0].score - top[1].score) < 0.75:
        inconclusive = True

    most_likely = None if inconclusive else top[0]

    notes = []
    if inconclusive:
        notes.append("Signals are weak or conflicting; marking result as inconclusive.")

    return AnalysisResult(
        top_causes=top,
        most_likely=most_likely,
        inconclusive=inconclusive,
        confidence_pct=confidence_pct,
        notes=notes,
    )
