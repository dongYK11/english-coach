---
description: Save expressions to your English notebook (no argument saves every table from the last reply)
argument-hint: "[expression, e.g. clear the air]"
allowed-tools: Bash(cat:*), Bash(echo:*)
---
Notebook: !`cat ~/.claude/english-coach-notebook 2>/dev/null || echo none`
Native language: !`cat ~/.claude/english-coach-language 2>/dev/null || echo Korean`
Page source: !`echo "${CLAUDE_PLUGIN_ROOT}/notebook/index.html"`

Save to the user's English notebook: $ARGUMENTS
If that is empty, save every expression that has a table in your last reply.

1. For each expression, take its most recent English Expression or From my reply table in this conversation. If there is none, write it now. The chat shows a compact table; the notebook always gets the full one, so add any missing rows: Origin (the literal image or history, briefly; if unsure, say so), Synonyms (one to three) and Antonym (one), next to Meaning, the native-language rows and the three examples.
2. If the notebook above is `none`, create it: publish the page source with the artifact tools' publish_files (as `index.html`, title "My English notebook", icon "book"), then declare the capabilities `{"db": {}, "tts": {}}`, then write `{"slug": "<slug>", "url": "<url>"}` to `~/.claude/english-coach-notebook`.
3. Each expression is the document `words/<id>`, where id is the expression in lowercase with every run of other characters than a–z and 0–9 replaced by `-`. Its fields: `expr`, `type` (phrasal verb, idiom, pattern, word or expression), `added` (today, YYYY-MM-DD, local date), `lang` (the native language above), and `senses`: a list of objects with `meaning`, `origin`, `nativeGeneral`, `exGeneral`, `nativeHere`, `exHere`, `exSame`, `synonyms`, `antonym`, the table's rows in order (join several example sentences with ` / `; leave out a row that is `—`).
4. Read the document with db_get first. If it does not exist, `set` it. If it exists, `update` it with ifVersion, keeping its added date: when one of its senses has the same meaning, append the new `exHere` sentences to that sense's `exHere` (skip any already there); otherwise append the new sense.
5. Reply with one line per expression (saved, examples added, new sense added, or already there) and the notebook's url.

If the artifact tools are not available in this session, append each document as one JSON line to `~/.claude/english-coach-notes.jsonl` instead, and say that the notebook page needs the claude.ai artifact tools.
