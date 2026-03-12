from __future__ import annotations

import json
import urllib.error
import urllib.request

from internet_why.models import OutageSignal


def collect_outage_signals(enabled: bool) -> list[OutageSignal]:
    if not enabled:
        return []

    url = "https://www.cloudflarestatus.com/api/v2/status.json"
    req = urllib.request.Request(url, headers={"accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=2.5) as response:
            payload = json.loads(response.read().decode("utf-8"))
        indicator = payload.get("status", {}).get("indicator", "unknown")
        description = payload.get("status", {}).get("description", "unknown")
        return [OutageSignal(provider="cloudflare", status=indicator, detail=description)]
    except (urllib.error.URLError, TimeoutError, ValueError, OSError) as exc:
        return [OutageSignal(provider="cloudflare", status="unavailable", detail=str(exc))]
