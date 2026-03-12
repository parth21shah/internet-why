from __future__ import annotations

from statistics import mean


def compare_with_last(current: dict, previous: dict | None) -> list[str]:
    if not previous:
        return ["No previous run found."]

    lines: list[str] = []

    current_lat = [
        mean(item.get("samples_ms", [])) for item in current.get("latency", []) if item.get("samples_ms")
    ]
    prev_lat = [
        mean(item.get("samples_ms", [])) for item in previous.get("latency", []) if item.get("samples_ms")
    ]
    if current_lat and prev_lat:
        delta = mean(current_lat) - mean(prev_lat)
        lines.append(f"Average latency delta: {delta:+.1f} ms")

    current_dns = [item.get("elapsed_ms") for item in current.get("dns", []) if item.get("elapsed_ms") is not None]
    prev_dns = [item.get("elapsed_ms") for item in previous.get("dns", []) if item.get("elapsed_ms") is not None]
    if current_dns and prev_dns:
        delta = mean(current_dns) - mean(prev_dns)
        lines.append(f"Average DNS time delta: {delta:+.1f} ms")

    if not lines:
        lines.append("Not enough comparable data.")

    return lines
