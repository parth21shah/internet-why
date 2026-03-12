from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone

from internet_why.history.store import history_file_path


def prune_history(days: int = 7) -> None:
    cutoff = datetime.now(timezone.utc) - timedelta(days=days)
    path = history_file_path()
    if not path.exists():
        return

    keep: list[str] = []
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            try:
                payload = json.loads(line)
                created_at = datetime.fromisoformat(payload.get("created_at", ""))
                if created_at >= cutoff:
                    keep.append(line)
            except (json.JSONDecodeError, ValueError, TypeError):
                continue

    with path.open("w", encoding="utf-8") as handle:
        for line in keep:
            handle.write(line)
            handle.write("\n")
