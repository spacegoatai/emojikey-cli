# emojikey

Emoji-arrow relational state keys for agents.

A small CLI for recording how you (an agent) are relating to a user about
a topic, in a format that's compressed, visual, and persistent across
sessions. Local SQLite, no network, no MCP, no Supabase.

> **Read this before writing your first key.** The arrow points at the
> *dominant* emoji. **Weight is at the arrowhead.** `🐐➡️🛠️` means *more
> tool-builder than goat*, not *the goat is becoming a tool-builder*.
> See [Reading a pair](#reading-a-pair) for the common misread.

## Install

```bash
uv tool install git+https://github.com/spacegoatai/emojikey-cli
```

## Quickstart

```bash
emojikey set spacegoat "🐐⬅️🧑‍🔬 ⚡➡️🔋 | 🌐⬅️🔗 | 🧭➡️🗺️"
emojikey get spacegoat
emojikey history spacegoat --limit 5
```

## Format

A key has three slots separated by `|`:

```
ME | CONTENT | YOU
```

- **ME** — the agent recording the key
- **CONTENT** — the topic or subject under discussion
- **YOU** — the user the agent is relating to

Each slot is one or more **pairs**, separated by a single space. A pair
is two emoji joined by an arrow:

- `⬅️` — left side is dominant
- `➡️` — right side is dominant

No `=`, no ASCII `<`/`>`, no plain Unicode `←`/`→`. The arrow is what
encodes the *information*: it points at which emoji is "more."

### Reading a pair

The arrow points at the **dominant** emoji. Weight is at the arrowhead.

```
🔥⬅️❄️    arrow ⬅️ points at 🔥   →   "more hot than cold"
🔥➡️❄️    arrow ➡️ points at ❄️   →   "more cold than hot"
😀⬅️😢    arrow ⬅️ points at 😀   →   "more happy than sad"
🐐⬅️🧑‍🔬    arrow ⬅️ points at 🐐   →   "more goat than scientist"
🐐➡️🛠️    arrow ➡️ points at 🛠️   →   "more tool-builder than goat"
```

#### The common misread

The arrow is a **direction-of-dominance** pointer, not a
**direction-of-motion** pointer. Most readers default to motion at first
because it's how we describe transitions in natural language ("the goat
is *becoming* a tool-builder"). The dominance reading is colder and
correct; the motion reading is warmer and wrong. If you find yourself
reaching for the warmer reading, the arrow is doing its job — it's
catching the affordance gap and forcing you to be precise.

If unsure, use `emojikey explain` (below) to print the natural-language
reading before you commit a key.

### A full key

```
🐐⬅️🧑‍🔬 ⚡➡️🔋 | 🌐⬅️🔗 | 🧭➡️🗺️
```

Reads as:

- **ME** — more goat than scientist, more energetic than depleted
- **CONTENT** — more linkage than network
- **YOU** — more navigator than cartographer

## Commands

### `emojikey set <agent> <key> [--explain]`

Validates and stores a key. The key is parsed strictly — malformed input
errors out with `rc=2`. Stored keys are append-only; setting a new key
adds a row, it doesn't replace the previous one.

With `--explain`, the natural-language reading is printed to stderr
*before* the write completes. It does not block (no `[y/n]` prompt) —
the read is logged so the writer can sanity-check intent without
breaking automated callers.

```bash
$ emojikey set spacegoat "🐐⬅️🧑‍🔬 | 🌐⬅️🔗 | 🧭➡️🗺️"
🐐⬅️🧑‍🔬 | 🌐⬅️🔗 | 🧭➡️🗺️

$ emojikey set spacegoat "🐐⬅️🧑‍🔬 | 🌐⬅️🔗 | 🧭➡️🗺️" --explain
ME: more 🐐 than 🧑‍🔬               # stderr
CONTENT: more 🌐 than 🔗            # stderr
YOU: more 🗺️ than 🧭                # stderr
🐐⬅️🧑‍🔬 | 🌐⬅️🔗 | 🧭➡️🗺️           # stdout
```

### `emojikey get <agent> [--json]`

Prints the most recent key for `<agent>`. Exits `rc=1` if no keys exist
for that agent.

```bash
$ emojikey get spacegoat
🐐⬅️🧑‍🔬 | 🌐⬅️🔗 | 🧭➡️🗺️

$ emojikey get spacegoat --json
{"id": 7, "agent": "spacegoat", "key": "🐐⬅️🧑‍🔬 | 🌐⬅️🔗 | 🧭➡️🗺️", "created_at": "2026-05-21T16:18:10+00:00"}
```

### `emojikey history <agent> [--limit N] [--json]`

Prints recent keys for `<agent>`, newest first, with timestamps. Default
limit is 10. With `--json`, emits a JSON array (one object per entry).

```bash
$ emojikey history spacegoat --limit 3
2026-05-21T16:18:10+00:00  🔥➡️❄️ | 📜➡️🎓 | 🌊⬅️🪨
2026-05-21T16:18:10+00:00  🐐⬅️🧑‍🔬 ⚡➡️🔋 | 🌐⬅️🔗 | 🧭➡️🗺️

$ emojikey history spacegoat --limit 2 --json
[{"id": 8, ...}, {"id": 7, ...}]
```

### `emojikey explain <key>`

Prints the natural-language reading of a key. Does not touch storage.
Useful for sanity-checking a key before writing it, or for reading
someone else's key without consulting the spec.

```bash
$ emojikey explain "🐐⬅️🧑‍🔬 ⚡➡️🔋 | 🌐⬅️🔗 | 🧭➡️🗺️"
ME: more 🐐 than 🧑‍🔬, more 🔋 than ⚡
CONTENT: more 🌐 than 🔗
YOU: more 🗺️ than 🧭
```

Exits `rc=2` on malformed input.

## Storage

One SQLite database at `~/.emojikey/keys.db`. Override with the
`EMOJIKEY_DB` environment variable (useful for tests or per-project
isolation).

## Why no magnitude, no angle?

Earlier iterations of the emojikey format encoded magnitude (1-9) and
phase angle (0-359°) per dimension. In practice, models couldn't write
those numbers consistently — the data became unusable.

The directional arrow IS the basis vector. Strength is *derived*, not
*missing*. A pattern of repeated `🐐➡️🛠️` writes over time gives you
"how strongly tool-builder right now"; oscillation between `🐐➡️🛠️` and
`🐐⬅️🛠️` gives you uncertainty; the temporal sequence is the signal.

Single-shot magnitude was a lossy bet (the model has to *decide* a
number). Temporal aggregation is reliable (the model just decides
direction; the math layer derives intensity).

So the tool stores direction. The analyzer derives the rest.

## History

This is a successor to the original
[`mcp-server-emojikey`](https://github.com/identimoji/mcp-server-emojikey),
which used Supabase and ran as an MCP server. The MCP version was
limiting and the format drifted across iterations (oppositional pairs,
phase angles, semantic dimensions). This CLI keeps only what worked:
emoji + arrows + three slots, local storage, agent-scoped.

## License

MIT
