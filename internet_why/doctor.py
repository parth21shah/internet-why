from __future__ import annotations

import socket
import sys
from pathlib import Path

from internet_why.history.store import history_file_path


def run_doctor() -> tuple[int, list[str]]:
    lines: list[str] = []
    warnings: list[str] = []

    lines.append("internet-why doctor")
    lines.append("-------------------")
    lines.append(f"Python: {sys.version.split()[0]}")

    if sys.version_info < (3, 11):
        warnings.append("Python 3.11+ is recommended")

    try:
        with socket.create_connection(("1.1.1.1", 53), timeout=1.5):
            lines.append("Connectivity check: ok")
    except OSError as exc:
        warnings.append(f"Connectivity check failed: {exc}")
        lines.append("Connectivity check: failed")

    history_path = history_file_path()
    try:
        Path(history_path).parent.mkdir(parents=True, exist_ok=True)
        Path(history_path).parent.joinpath(".write_test").write_text("ok", encoding="utf-8")
        Path(history_path).parent.joinpath(".write_test").unlink(missing_ok=True)
        lines.append(f"History path writable: {history_path}")
    except OSError as exc:
        warnings.append(f"History path not writable: {exc}")

    if warnings:
        lines.append("Warnings:")
        lines.extend([f"- {w}" for w in warnings])
        return 1, lines

    lines.append("All checks passed.")
    return 0, lines
