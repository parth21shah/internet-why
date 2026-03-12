from internet_why.analysis.causes import CAUSE_DNS_DELAY, CAUSE_ISP_CONGESTION, CAUSE_LOCAL_ISSUE, CAUSE_ROUTING
from internet_why.analysis.rules import analyze
from internet_why.models import DnsSignal, LatencySignal, OutageSignal, RouteSignal


def _latency(avg: float, loss: float, count: int = 4) -> LatencySignal:
    return LatencySignal(target="1.1.1.1", family="ipv4", samples_ms=[avg] * count, packet_loss_pct=loss)


def test_analyze_prefers_dns_delay_when_system_dns_is_much_slower() -> None:
    result = analyze(
        latency=[_latency(40, 0.0)],
        dns=[
            DnsSignal("system", "example.com", 250, True),
            DnsSignal("cloudflare-doh", "example.com", 55, True),
            DnsSignal("google-doh", "example.com", 60, True),
        ],
        route=RouteSignal(target="1.1.1.1", available=True, summary="stable", unstable=False),
        outages=[],
        offline_detected=False,
    )
    assert result.top_causes[0].name == CAUSE_DNS_DELAY


def test_analyze_prefers_routing_for_unstable_long_path() -> None:
    result = analyze(
        latency=[_latency(130, 0.5)],
        dns=[DnsSignal("system", "example.com", 35, True)],
        route=RouteSignal(
            target="1.1.1.1",
            available=True,
            summary="Route-path behavior appears unstable.",
            hop_estimate=16,
            attempted_hops=16,
            timeout_hops=6,
            latency_spread_ms=155,
            unstable=True,
        ),
        outages=[],
        offline_detected=False,
    )
    assert result.top_causes[0].name == CAUSE_ROUTING


def test_analyze_prefers_local_issue_on_offline_and_loss() -> None:
    result = analyze(
        latency=[_latency(90, 7.0)],
        dns=[DnsSignal("system", "example.com", None, False, "timeout")],
        route=RouteSignal(target="1.1.1.1", available=False, summary="unavailable"),
        outages=[OutageSignal("cloudflare", "none")],
        offline_detected=True,
    )
    assert result.top_causes[0].name == CAUSE_LOCAL_ISSUE


def test_analyze_marks_isp_congestion_for_high_latency_low_loss() -> None:
    result = analyze(
        latency=[_latency(190, 0.1)],
        dns=[DnsSignal("system", "example.com", 45, True)],
        route=RouteSignal(target="1.1.1.1", available=True, summary="stable", unstable=False),
        outages=[],
        offline_detected=False,
    )
    assert result.top_causes[0].name == CAUSE_ISP_CONGESTION
