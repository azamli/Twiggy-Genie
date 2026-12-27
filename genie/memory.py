"""Har user ki chat memory. Server restart par khali ho jati hai."""
from dataclasses import dataclass, field


@dataclass
class Session:
    history: list = field(default_factory=list)
    pending: dict | None = None  # aakhri preview, "yes" ka intezaar
    large_ok: bool = False


_sessions: dict[int, Session] = {}


def get_session(user_id: int) -> Session:
    return _sessions.setdefault(user_id, Session())
