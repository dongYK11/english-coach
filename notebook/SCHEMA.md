# Notebook data

The one place that defines the notebook: how to create it and what its documents hold. The commands
(save, tree, present) include this file; `index.html` and `lib.js` read these fields. Change them together.

## Creating the notebook (only when `~/.claude/english-coach-notebook` does not exist)

1. Publish the page with the artifact tools' publish_files: `index.html` and `lib.js` from this folder
   (`${CLAUDE_PLUGIN_ROOT}/notebook/`), served as `index.html` and `lib.js`. Title "My English notebook", icon "book".
2. Declare its capabilities: `{"db": {}, "tts": {}}`.
3. Write `{"slug": "<slug>", "url": "<url>"}` to `~/.claude/english-coach-notebook`.

Without the artifact tools, append each document as one JSON line `{"path": ..., "data": ...}` to
`~/.claude/english-coach-notes.jsonl`, and tell the user the notebook page needs the claude.ai artifact tools.

## Ids and writing

- A document id is its name (expression or talk title) in lowercase, with every run of characters other than
  a–z and 0–9 replaced by `-`, trimmed of `-`.
- Read a document with db_get before writing it. `set` a new one; `update` an existing one with its ifVersion.
- Dates are today's local date, `YYYY-MM-DD`.

## `words/<id>`: one expression

| Field | Value |
|---|---|
| `expr` | the expression |
| `type` | `phrasal verb`, `idiom`, `pattern`, `word` or `expression` |
| `added` | the date it was first saved; never changed |
| `lang` | the user's native language |
| `order` | optional: position in an imported note |
| `senses` | a list, one object per meaning, fields below |

Each sense holds the full table, even though the chat shows a compact one: `meaning`, `origin` (the literal
image or history, briefly; if unsure, say so), `nativeGeneral`, `exGeneral`, `nativeHere`, `exHere`, `exSame`,
`synonyms` (one to three), `antonym` (one). Join several example sentences with ` / `. Leave out a field that
would be `—`.

Saving an expression that exists: if one of its senses has the same meaning, append the new `exHere`
sentences to that sense's `exHere`, skipping any already there; otherwise append the new sense.

## `talks/<id>`: one claim tree and its presentation

| Field | Value |
|---|---|
| `title` | the talk's title |
| `claim` | the main claim, one sentence |
| `outline` | the whole tree as plain text: one point per line, two spaces of indent per level, any depth, no tree glyphs or bullets, every point kept as it is |
| `updated` | the date of the last change |
| `speech` | once presented: one row per outline line, in order, `{depth, point, say}`; depth 0 is the main claim; a last row `{depth: 0, point: "Closing", say}` |
| `presentedOutline` | the `outline` the speech was written from, exactly; the page flags the talk when they differ |

Saving a tree replaces `title`, `claim`, `outline` and `updated`, and keeps `speech` and `presentedOutline`.
