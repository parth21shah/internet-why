from __future__ import annotations

import json
import socket
import time
import urllib.error
import urllib.request
from collections.abc import Iterable

from internet_why.models import DnsSignal


DEFAULT_DOMAINS = ["example.com", "cloudflare.com", "google.com"]


def _system_lookup(domain: str) -> DnsSignal:
    start = time.perf_counter()
    try:
        socket.getaddrinfo(domain, 80)
        elapsed_ms = (time.perf_counter() - start) * 1000.0
        return DnsSignal("system", domain, round(elapsed_ms, 2), True)
    except OSError as exc:
        return DnsSignal("system", domain, None, False, str(exc))


def _doh_lookup(domain: str, name: str, url: str) -> DnsSignal:
    req = urllib.request.Request(url, headers={"accept": "application/dns-json"})
    start = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=2.5) as response:
            _ = json.loads(response.read().decode("utf-8"))
        elapsed_ms = (time.perf_counter() - start) * 1000.0
        return DnsSignal(name, domain, round(elapsed_ms, 2), True)
    except (urllib.error.URLError, TimeoutError, ValueError, OSError) as exc:
        return DnsSignal(name, domain, None, False, str(exc))


def collect_dns_signals(domains: Iterable[str] | None = None) -> list[DnsSignal]:
    domain_list = list(domains or DEFAULT_DOMAINS)
    results: list[DnsSignal] = []

    for domain in domain_list:
        results.append(_system_lookup(domain))
        results.append(
            _doh_lookup(
                domain,
                "cloudflare-doh",
                f"https://cloudflare-dns.com/dns-query?name={domain}&type=A",
            )
        )
        results.append(
            _doh_lookup(
                domain,
                "google-doh",
                f"https://dns.google/resolve?name={domain}&type=A",
            )
        )

    return results
