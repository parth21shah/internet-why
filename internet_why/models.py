from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any


@dataclass(slots=True)
class LatencySignal:
    target: str
    family: str
    samples_ms: list[float]
    packet_loss_pct: float
    error: str | None = None


@dataclass(slots=True)
class DnsSignal:
    resolver: str
    domain: str
    elapsed_ms: float | None
    success: bool
    error: str | None = None


@dataclass(slots=True)
class RouteSignal:
    target: str
    available: bool
    summary: str
    hop_estimate: int | None = None
    attempted_hops: int = 0
    timeout_hops: int = 0
    latency_spread_ms: float | None = None
    unstable: bool = False


@dataclass(slots=True)
class OutageSignal:
    provider: str
    status: str
    detail: str | None = None


@dataclass(slots=True)
class CauseScore:
    name: str
    score: float
    reasons: list[str] = field(default_factory=list)


@dataclass(slots=True)
class AnalysisResult:
    top_causes: list[CauseScore]
    most_likely: CauseScore | None
    inconclusive: bool
    confidence_pct: int
    notes: list[str] = field(default_factory=list)


@dataclass(slots=True)
class DiagnosticSnapshot:
    created_at: str
    warnings: list[str]
    latency: list[LatencySignal]
    dns: list[DnsSignal]
    route: RouteSignal
    outages: list[OutageSignal]
    analysis: AnalysisResult
    next_steps: list[str]

    @staticmethod
    def new(
        warnings: list[str],
        latency: list[LatencySignal],
        dns: list[DnsSignal],
        route: RouteSignal,
        outages: list[OutageSignal],
        analysis: AnalysisResult,
        next_steps: list[str],
    ) -> "DiagnosticSnapshot":
        timestamp = datetime.now(tz=timezone.utc).isoformat()
        return DiagnosticSnapshot(
            created_at=timestamp,
            warnings=warnings,
            latency=latency,
            dns=dns,
            route=route,
            outages=outages,
            analysis=analysis,
            next_steps=next_steps,
        )


def to_dict(snapshot: DiagnosticSnapshot) -> dict[str, Any]:
    return asdict(snapshot)
