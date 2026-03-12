from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from platformdirs import user_data_dir

APP_NAME = "internet-why"
APP_AUTHOR = "internet-why"


def history_dir_path() -> Path:
    return Path(user_data_dir(APP_NAME, APP_AUTHOR))


def history_file_path() -> Path:
    return history_dir_path() / "history.jsonl"


def append_history(record: dict[str, Any]) -> None:
    path = history_file_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(record))
        handle.write("\n")


def load_recent(limit: int = 1) -> list[dict[str, Any]]:
    path = history_file_path()
    if not path.exists():
        return []

    with path.open("r", encoding="utf-8") as handle:
        lines = [line.strip() for line in handle if line.strip()]

    parsed = []
    for line in lines[-limit:]:
        try:
            parsed.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    return parsed
