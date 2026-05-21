"""SQLite storage for emojikeys.

One table, append-only inserts. Database lives at ~/.emojikey/keys.db
unless overridden via the EMOJIKEY_DB env var (useful for tests).
"""

import os
import sqlite3
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path


SCHEMA = """
CREATE TABLE IF NOT EXISTS keys (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    agent       TEXT    NOT NULL,
    key         TEXT    NOT NULL,
    created_at  TEXT    NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_keys_agent_time ON keys(agent, created_at DESC);
"""


@dataclass(frozen=True)
class Entry:
    id: int
    agent: str
    key: str
    created_at: str  # ISO-8601 UTC


def db_path() -> Path:
    override = os.environ.get("EMOJIKEY_DB")
    if override:
        return Path(override).expanduser()
    return Path.home() / ".emojikey" / "keys.db"


def _connect() -> sqlite3.Connection:
    path = db_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.executescript(SCHEMA)
    return conn


def insert(agent: str, key: str) -> Entry:
    created_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with _connect() as conn:
        cur = conn.execute(
            "INSERT INTO keys (agent, key, created_at) VALUES (?, ?, ?)",
            (agent, key, created_at),
        )
        row_id = cur.lastrowid
        assert row_id is not None
    return Entry(id=row_id, agent=agent, key=key, created_at=created_at)


def latest(agent: str) -> Entry | None:
    with _connect() as conn:
        row = conn.execute(
            "SELECT id, agent, key, created_at FROM keys "
            "WHERE agent = ? ORDER BY id DESC LIMIT 1",
            (agent,),
        ).fetchone()
    if row is None:
        return None
    return Entry(**dict(row))


def history(agent: str, limit: int = 10) -> list[Entry]:
    with _connect() as conn:
        rows = conn.execute(
            "SELECT id, agent, key, created_at FROM keys "
            "WHERE agent = ? ORDER BY id DESC LIMIT ?",
            (agent, limit),
        ).fetchall()
    return [Entry(**dict(r)) for r in rows]
