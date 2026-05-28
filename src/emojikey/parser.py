"""Strict parser for emojikey strings.

Format:
    <slot> | <slot> | <slot>

Exactly three slots, separated by `|` (with optional surrounding whitespace).
Slot semantics, by position:
    1. ME      — the agent
    2. CONTENT — the topic / subject of relation
    3. YOU     — the user

Each slot is one or more pairs, separated by a single space.

A pair is:
    <left><arrow><right>
where <arrow> is exactly ⬅️ (U+2B05 U+FE0F) or ➡️ (U+27A1 U+FE0F),
the arrow points at the dominant side, and <left>/<right> are non-empty
emoji clusters containing no whitespace, no `|`, and no arrow.

Strict: any deviation raises EmojikeyParseError with a clear message.
"""

from dataclasses import dataclass

ARROW_LEFT = "⬅️"   # ⬅️
ARROW_RIGHT = "➡️"  # ➡️


class EmojikeyParseError(ValueError):
    """Raised when an emojikey string fails strict validation."""


@dataclass(frozen=True)
class Pair:
    left: str
    arrow: str  # ARROW_LEFT or ARROW_RIGHT
    right: str

    def __str__(self) -> str:
        return f"{self.left}{self.arrow}{self.right}"

    @property
    def dominant(self) -> str:
        return self.left if self.arrow == ARROW_LEFT else self.right

    @property
    def recessive(self) -> str:
        return self.right if self.arrow == ARROW_LEFT else self.left

    def explain(self) -> str:
        return f"more {self.dominant} than {self.recessive}"


@dataclass(frozen=True)
class Key:
    me: tuple[Pair, ...]
    content: tuple[Pair, ...]
    you: tuple[Pair, ...]

    def __str__(self) -> str:
        return " | ".join(
            " ".join(str(p) for p in slot)
            for slot in (self.me, self.content, self.you)
        )

    def explain(self) -> str:
        slots = (("ME", self.me), ("CONTENT", self.content), ("YOU", self.you))
        return "\n".join(
            f"{name}: " + ", ".join(p.explain() for p in pairs)
            for name, pairs in slots
        )


def _parse_pair(text: str) -> Pair:
    if not text:
        raise EmojikeyParseError("empty pair")

    has_left = ARROW_LEFT in text
    has_right = ARROW_RIGHT in text
    if has_left and has_right:
        raise EmojikeyParseError(
            f"pair {text!r} contains both ⬅️ and ➡️; use exactly one arrow"
        )
    if not has_left and not has_right:
        raise EmojikeyParseError(
            f"pair {text!r} has no arrow; expected emoji⬅️emoji or emoji➡️emoji"
        )

    arrow = ARROW_LEFT if has_left else ARROW_RIGHT
    if text.count(arrow) > 1:
        raise EmojikeyParseError(
            f"pair {text!r} has multiple {arrow} arrows; use exactly one"
        )

    left, right = text.split(arrow)
    if not left:
        raise EmojikeyParseError(f"pair {text!r} missing left side of arrow")
    if not right:
        raise EmojikeyParseError(f"pair {text!r} missing right side of arrow")
    if "|" in left or "|" in right:
        raise EmojikeyParseError(f"pair {text!r} contains `|` (slot separator)")
    return Pair(left=left, arrow=arrow, right=right)


def _parse_slot(text: str, slot_name: str) -> tuple[Pair, ...]:
    text = text.strip()
    if not text:
        raise EmojikeyParseError(f"slot {slot_name} is empty")
    pairs = tuple(_parse_pair(p) for p in text.split(" ") if p)
    if not pairs:
        raise EmojikeyParseError(f"slot {slot_name} has no pairs")
    return pairs


def parse(key_str: str) -> Key:
    """Parse a key string, raising EmojikeyParseError on any malformed input."""
    parts = key_str.split("|")
    if len(parts) != 3:
        raise EmojikeyParseError(
            f"expected 3 slots separated by `|`, got {len(parts)}: {key_str!r}"
        )
    me = _parse_slot(parts[0], "ME")
    content = _parse_slot(parts[1], "CONTENT")
    you = _parse_slot(parts[2], "YOU")
    return Key(me=me, content=content, you=you)


def normalize(key_str: str) -> str:
    """Parse and re-emit a key in canonical form (single spaces, ` | ` separators)."""
    return str(parse(key_str))
