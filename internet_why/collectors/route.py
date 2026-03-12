from __future__ import annotations

import errno
import socket
import statistics
import time

from internet_why.models import RouteSignal


def collect_route_signal(
    target: str = "1.1.1.1",
    timeout: float = 1.2,
    max_hops: int = 18,
    port: int = 443,
) -> RouteSignal:
    attempted_hops = 0
    timeout_hops = 0
    hop_estimate: int | None = None

    for ttl in range(1, max_hops + 1):
        attempted_hops += 1
        sock: socket.socket | None = None
        start = time.perf_counter()
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(timeout)
            sock.setsockopt(socket.IPPROTO_IP, socket.IP_TTL, ttl)
            code = sock.connect_ex((target, port))
            _ = (time.perf_counter() - start) * 1000.0

            if code == 0:
                hop_estimate = ttl
                break

            if code in {errno.ETIMEDOUT, errno.EHOSTUNREACH, errno.ENETUNREACH}:
                timeout_hops += 1
                continue
        except (OSError, TimeoutError):
            timeout_hops += 1
            continue
        finally:
            if sock is not None:
                sock.close()

    if attempted_hops == 0:
        return RouteSignal(
            target=target,
            available=False,
            summary="Route-path analysis unavailable.",
        )

    stability_rtts_ms: list[float] = []
    if hop_estimate is not None:
        for _ in range(4):
            probe_sock: socket.socket | None = None
            probe_start = time.perf_counter()
            try:
                probe_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                probe_sock.settimeout(timeout)
                code = probe_sock.connect_ex((target, port))
                if code == 0:
                    stability_rtts_ms.append((time.perf_counter() - probe_start) * 1000.0)
            except (OSError, TimeoutError):
                continue
            finally:
                if probe_sock is not None:
                    probe_sock.close()

    spread = (max(stability_rtts_ms) - min(stability_rtts_ms)) if len(stability_rtts_ms) > 1 else 0.0
    jitter = statistics.pstdev(stability_rtts_ms) if len(stability_rtts_ms) > 1 else 0.0
    unstable = spread > 120 or jitter > 45

    if hop_estimate is not None:
        summary = f"Estimated path length: {hop_estimate} hops."
    else:
        summary = "Unable to estimate full path length; destination not reached within hop budget."

    if unstable:
        summary += " Route-path behavior appears unstable."
    else:
        summary += " Route-path behavior appears stable."

    return RouteSignal(
        target=target,
        available=True,
        summary=summary,
        hop_estimate=hop_estimate,
        attempted_hops=attempted_hops,
        timeout_hops=timeout_hops,
        latency_spread_ms=round(spread, 2),
        unstable=unstable,
    )
