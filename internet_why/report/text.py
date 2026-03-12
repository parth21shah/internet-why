from __future__ import annotations

from statistics import mean

from internet_why.models import DiagnosticSnapshot


def _mask_target(value: str) -> str:
    if ":" in value:
        return "xxxx:..."
    if "." in value:
        parts = value.split(".")
        if len(parts) == 4:
            return f"{parts[0]}.{parts[1]}.*.*"
    return "redacted"


def render_text(snapshot: DiagnosticSnapshot, redact: bool = False, compare_lines: list[str] | None = None) -> str:
    lines: list[str] = []
    lines.append("internet-why diagnostics")
    lines.append("-----------------------")

    for item in snapshot.latency:
        target = _mask_target(item.target) if redact else item.target
        if item.samples_ms:
            avg = mean(item.samples_ms)
            lines.append(
                f"Latency ({item.family}, {target}): {avg:.1f} ms | Loss: {item.packet_loss_pct:.1f}%"
            )
        else:
            lines.append(
                f"Latency ({item.family}, {target}): unavailable | Loss: {item.packet_loss_pct:.1f}%"
            )

    for item in snapshot.dns:
        state = f"{item.elapsed_ms:.1f} ms" if item.elapsed_ms is not None else f"failed ({item.error})"
        lines.append(f"DNS ({item.resolver}, {item.domain}): {state}")

    lines.append(f"Route signal: {snapshot.route.summary}")
    if snapshot.route.available:
        lines.append(
            "Route details: "
            f"attempted_hops={snapshot.route.attempted_hops}, "
            f"timeouts={snapshot.route.timeout_hops}, "
            f"hop_estimate={snapshot.route.hop_estimate if snapshot.route.hop_estimate is not None else 'n/a'}, "
            f"spread_ms={snapshot.route.latency_spread_ms if snapshot.route.latency_spread_ms is not None else 'n/a'}"
        )

    if snapshot.outages:
        for outage in snapshot.outages:
            lines.append(f"Outage ({outage.provider}): {outage.status} - {outage.detail or 'n/a'}")

    if snapshot.warnings:
        lines.append("Warnings:")
        lines.extend([f"- {w}" for w in snapshot.warnings])

    lines.append("Possible causes:")
    for idx, cause in enumerate(snapshot.analysis.top_causes, start=1):
        lines.append(f"  {idx}) {cause.name} ({cause.score:.1f})")

    if snapshot.analysis.inconclusive or snapshot.analysis.most_likely is None:
        lines.append("Most likely cause: Inconclusive")
    else:
        lines.append(
            f"Most likely cause: {snapshot.analysis.most_likely.name} ({snapshot.analysis.confidence_pct}%)"
        )

    if snapshot.analysis.notes:
        lines.extend([f"Note: {note}" for note in snapshot.analysis.notes])

    lines.append("What to try next:")
    lines.extend([f"- {step}" for step in snapshot.next_steps])

    if compare_lines:
        lines.append("Compared to previous run:")
        lines.extend([f"- {line}" for line in compare_lines])

    return "\n".join(lines)
