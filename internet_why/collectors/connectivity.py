from __future__ import annotations

import socket


def has_basic_connectivity(timeout: float = 1.5) -> tuple[bool, str | None]:
    try:
        with socket.create_connection(("1.1.1.1", 53), timeout=timeout):
            return True, None
    except OSError as exc:
        return False, str(exc)
