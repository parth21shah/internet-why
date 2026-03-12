from __future__ import annotations

import json

from internet_why.models import DiagnosticSnapshot, to_dict


def render_json(snapshot: DiagnosticSnapshot, compare: list[str] | None = None) -> str:
    payload = to_dict(snapshot)
    if compare:
        payload["compare_last"] = compare
    return json.dumps(payload, indent=2)
