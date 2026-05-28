"""Tests for emojikey.parser — strict format validation."""

import pytest

from emojikey.parser import (
    ARROW_LEFT,
    ARROW_RIGHT,
    EmojikeyParseError,
    Pair,
    parse,
    normalize,
)


# ────────────────────────── valid keys ──────────────────────────


def test_single_pair_per_slot():
    key = parse("🔥⬅️❄️ | 😀➡️😢 | 🌊⬅️🪨")
    assert key.me == (Pair("🔥", ARROW_LEFT, "❄️"),)
    assert key.content == (Pair("😀", ARROW_RIGHT, "😢"),)
    assert key.you == (Pair("🌊", ARROW_LEFT, "🪨"),)


def test_multiple_pairs_per_slot():
    key = parse("🐐⬅️🧑‍🔬 ⚡➡️🔋 | 🌐⬅️🔗 📜➡️🎓 | 🧭➡️🗺️")
    assert len(key.me) == 2
    assert len(key.content) == 2
    assert len(key.you) == 1
    assert key.me[0].dominant == "🐐"
    assert key.me[1].dominant == "🔋"


def test_zwj_emoji_clusters_preserved():
    # 🧑‍🔬 is U+1F9D1 U+200D U+1F52C — must survive intact
    key = parse("🧑‍🔬⬅️🐐 | 🌐⬅️🔗 | 🧭➡️🗺️")
    assert key.me[0].left == "🧑‍🔬"
    assert key.me[0].right == "🐐"


def test_normalize_roundtrip():
    original = "🐐⬅️🧑‍🔬 ⚡➡️🔋 | 🌐⬅️🔗 | 🧭➡️🗺️"
    assert normalize(original) == original


def test_normalize_collapses_extra_whitespace():
    messy = "  🐐⬅️🧑‍🔬   ⚡➡️🔋  |  🌐⬅️🔗  |  🧭➡️🗺️  "
    assert normalize(messy) == "🐐⬅️🧑‍🔬 ⚡➡️🔋 | 🌐⬅️🔗 | 🧭➡️🗺️"


# ────────────────────────── invalid keys ──────────────────────────


def test_rejects_wrong_slot_count():
    with pytest.raises(EmojikeyParseError, match="expected 3 slots"):
        parse("🔥⬅️❄️ | 😀➡️😢")
    with pytest.raises(EmojikeyParseError, match="expected 3 slots"):
        parse("🔥⬅️❄️ | 😀➡️😢 | 🌊⬅️🪨 | extra")


def test_rejects_pair_with_no_arrow():
    with pytest.raises(EmojikeyParseError, match="no arrow"):
        parse("🔥❄️ | 😀➡️😢 | 🌊⬅️🪨")


def test_rejects_ascii_less_than_arrow():
    with pytest.raises(EmojikeyParseError, match="no arrow"):
        parse("🔥<❄️ | 😀➡️😢 | 🌊⬅️🪨")


def test_rejects_plain_unicode_arrow():
    # ← is U+2190, not the emoji ⬅️ (U+2B05 U+FE0F)
    with pytest.raises(EmojikeyParseError, match="no arrow"):
        parse("🔥←❄️ | 😀➡️😢 | 🌊⬅️🪨")


def test_rejects_equals_arrow():
    with pytest.raises(EmojikeyParseError, match="no arrow"):
        parse("🔥=❄️ | 😀➡️😢 | 🌊⬅️🪨")


def test_rejects_both_arrows_in_one_pair():
    with pytest.raises(EmojikeyParseError, match="both"):
        parse("🔥⬅️❄️➡️🌊 | 😀➡️😢 | 🌊⬅️🪨")


def test_rejects_multiple_same_arrow_in_pair():
    with pytest.raises(EmojikeyParseError, match="multiple"):
        parse("🔥➡️❄️➡️🌊 | 😀➡️😢 | 🌊⬅️🪨")


def test_rejects_leading_arrow():
    with pytest.raises(EmojikeyParseError, match="missing left"):
        parse("⬅️❄️ | 😀➡️😢 | 🌊⬅️🪨")


def test_rejects_trailing_arrow():
    with pytest.raises(EmojikeyParseError, match="missing right"):
        parse("🔥⬅️ | 😀➡️😢 | 🌊⬅️🪨")


def test_rejects_empty_slot():
    with pytest.raises(EmojikeyParseError, match="ME is empty"):
        parse(" | 😀➡️😢 | 🌊⬅️🪨")
    with pytest.raises(EmojikeyParseError, match="CONTENT is empty"):
        parse("🔥⬅️❄️ |  | 🌊⬅️🪨")
    with pytest.raises(EmojikeyParseError, match="YOU is empty"):
        parse("🔥⬅️❄️ | 😀➡️😢 | ")


def test_pair_dominant():
    assert Pair("🔥", ARROW_LEFT, "❄️").dominant == "🔥"
    assert Pair("🔥", ARROW_RIGHT, "❄️").dominant == "❄️"


def test_pair_recessive():
    assert Pair("🔥", ARROW_LEFT, "❄️").recessive == "❄️"
    assert Pair("🔥", ARROW_RIGHT, "❄️").recessive == "🔥"


def test_pair_explain():
    assert Pair("🔥", ARROW_LEFT, "❄️").explain() == "more 🔥 than ❄️"
    assert Pair("🔥", ARROW_RIGHT, "❄️").explain() == "more ❄️ than 🔥"


def test_key_explain_single_pair_per_slot():
    key = parse("🔥⬅️❄️ | 😀➡️😢 | 🌊⬅️🪨")
    assert key.explain() == (
        "ME: more 🔥 than ❄️\n"
        "CONTENT: more 😢 than 😀\n"
        "YOU: more 🌊 than 🪨"
    )


def test_key_explain_multiple_pairs_per_slot():
    key = parse("🐐⬅️🧑‍🔬 ⚡➡️🔋 | 🌐⬅️🔗 | 🧭➡️🗺️")
    assert key.explain() == (
        "ME: more 🐐 than 🧑‍🔬, more 🔋 than ⚡\n"
        "CONTENT: more 🌐 than 🔗\n"
        "YOU: more 🗺️ than 🧭"
    )
