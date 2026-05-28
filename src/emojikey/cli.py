"""CLI entry point for emojikey.

Commands, kept deliberately small:

    emojikey set <agent> "<key>" [--explain]
    emojikey get <agent> [--json]
    emojikey history <agent> [--limit N] [--json]
    emojikey explain "<key>"
"""

import argparse
import json
import sys
from dataclasses import asdict

from emojikey import storage
from emojikey.parser import EmojikeyParseError, parse


def _cmd_set(args: argparse.Namespace) -> int:
    try:
        key = parse(args.key)
    except EmojikeyParseError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    canonical = str(key)
    if args.explain:
        print(key.explain(), file=sys.stderr)
    entry = storage.insert(args.agent, canonical)
    print(entry.key)
    return 0


def _cmd_get(args: argparse.Namespace) -> int:
    entry = storage.latest(args.agent)
    if entry is None:
        print(f"no key found for agent {args.agent!r}", file=sys.stderr)
        return 1
    if args.json:
        print(json.dumps(asdict(entry), ensure_ascii=False))
    else:
        print(entry.key)
    return 0


def _cmd_history(args: argparse.Namespace) -> int:
    entries = storage.history(args.agent, limit=args.limit)
    if not entries:
        print(f"no keys found for agent {args.agent!r}", file=sys.stderr)
        return 1
    if args.json:
        print(json.dumps([asdict(e) for e in entries], ensure_ascii=False))
    else:
        for e in entries:
            print(f"{e.created_at}  {e.key}")
    return 0


def _cmd_explain(args: argparse.Namespace) -> int:
    try:
        key = parse(args.key)
    except EmojikeyParseError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    print(key.explain())
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="emojikey",
        description="Emoji-arrow relational state keys (ME | CONTENT | YOU).",
    )
    sub = p.add_subparsers(dest="cmd", required=True)

    p_set = sub.add_parser("set", help="record a new key for an agent")
    p_set.add_argument("agent")
    p_set.add_argument("key", help='e.g. "🐐⬅️🧑‍🔬 | 🌐⬅️🔗 | 🧭➡️🗺️"')
    p_set.add_argument(
        "--explain",
        action="store_true",
        help="print natural-language reading to stderr (does not block write)",
    )
    p_set.set_defaults(func=_cmd_set)

    p_get = sub.add_parser("get", help="print the most recent key for an agent")
    p_get.add_argument("agent")
    p_get.add_argument("--json", action="store_true", help="emit JSON object")
    p_get.set_defaults(func=_cmd_get)

    p_hist = sub.add_parser("history", help="print recent keys for an agent")
    p_hist.add_argument("agent")
    p_hist.add_argument("--limit", type=int, default=10)
    p_hist.add_argument("--json", action="store_true", help="emit JSON array")
    p_hist.set_defaults(func=_cmd_history)

    p_explain = sub.add_parser(
        "explain",
        help='print natural-language reading of a key (no storage)',
    )
    p_explain.add_argument("key", help='e.g. "🐐⬅️🧑‍🔬 | 🌐⬅️🔗 | 🧭➡️🗺️"')
    p_explain.set_defaults(func=_cmd_explain)

    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
