"""Tests for emojikey.storage — SQLite roundtrip."""

import pytest

from emojikey import storage


@pytest.fixture(autouse=True)
def isolated_db(tmp_path, monkeypatch):
    monkeypatch.setenv("EMOJIKEY_DB", str(tmp_path / "keys.db"))
    yield


def test_insert_and_latest():
    storage.insert("spacegoat", "🐐⬅️🧑‍🔬 | 🌐⬅️🔗 | 🧭➡️🗺️")
    entry = storage.latest("spacegoat")
    assert entry is not None
    assert entry.agent == "spacegoat"
    assert entry.key == "🐐⬅️🧑‍🔬 | 🌐⬅️🔗 | 🧭➡️🗺️"


def test_latest_returns_most_recent():
    storage.insert("spacegoat", "first")
    storage.insert("spacegoat", "second")
    storage.insert("spacegoat", "third")
    assert storage.latest("spacegoat").key == "third"


def test_latest_missing_agent_returns_none():
    assert storage.latest("nobody") is None


def test_history_returns_descending():
    storage.insert("spacegoat", "first")
    storage.insert("spacegoat", "second")
    storage.insert("spacegoat", "third")
    rows = storage.history("spacegoat", limit=10)
    assert [r.key for r in rows] == ["third", "second", "first"]


def test_history_respects_limit():
    for n in range(5):
        storage.insert("spacegoat", f"key-{n}")
    rows = storage.history("spacegoat", limit=2)
    assert len(rows) == 2
    assert rows[0].key == "key-4"
    assert rows[1].key == "key-3"


def test_history_is_per_agent():
    storage.insert("spacegoat", "goat-key")
    storage.insert("lux", "lux-key")
    rows = storage.history("spacegoat", limit=10)
    assert [r.key for r in rows] == ["goat-key"]


def test_db_path_env_override(tmp_path, monkeypatch):
    monkeypatch.setenv("EMOJIKEY_DB", str(tmp_path / "custom.db"))
    assert storage.db_path() == tmp_path / "custom.db"
    storage.insert("a", "k")
    assert (tmp_path / "custom.db").exists()
