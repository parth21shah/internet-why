from __future__ import annotations

import socket
import time
from collections.abc import Iterable

from internet_why.models import LatencySignal


V4_TARGETS = ["1.1.1.1", "8.8.8.8"]
V6_TARGETS = ["2606:4700:4700::1111", "2001:4860:4860::8888"]


def _probe_once(target: str, family: int, timeout: float) -> float:
    start = time.perf_counter()
    with socket.socket(family, socket.SOCK_STREAM) as sock:
        sock.settimeout(timeout)
        sock.connect((target, 53))
    return (time.perf_counter() - start) * 1000.0


def _collect_for_family(
    targets: Iterable[str],
    family: int,
    family_label: str,
    count: int,
    timeout: float,
) -> list[LatencySignal]:
    results: list[LatencySignal] = []
    for target in targets:
        samples: list[float] = []
        errors = 0
        last_error: str | None = None
        for _ in range(count):
            try:
                samples.append(_probe_once(target, family, timeout))
            except OSError as exc:
                errors += 1
                last_error = str(exc)
        packet_loss_pct = (errors / max(1, count)) * 100.0
        results.append(
            LatencySignal(
                target=target,
                family=family_label,
                samples_ms=samples,
                packet_loss_pct=round(packet_loss_pct, 2),
                error=last_error if not samples else None,
            )
        )
    return results


def collect_latency_signals(count: int = 4, timeout: float = 1.5) -> list[LatencySignal]:
    all_results: list[LatencySignal] = []
    all_results.extend(_collect_for_family(V4_TARGETS, socket.AF_INET, "ipv4", count, timeout))

    try:
        socket.socket(socket.AF_INET6, socket.SOCK_STREAM).close()
        all_results.extend(_collect_for_family(V6_TARGETS, socket.AF_INET6, "ipv6", count, timeout))
    except OSError:
        pass

    return all_results
