---
description: Save the claim tree from this conversation as a talk in your notebook (the Talks tab)
argument-hint: "[talk title]"
allowed-tools: Bash(cat:*), Bash(echo:*)
---
Notebook: !`cat ~/.claude/english-coach-notebook 2>/dev/null || echo none`
Page source: !`echo "${CLAUDE_PLUGIN_ROOT}/notebook/index.html"`

Save the latest claim tree in this conversation as a talk: $ARGUMENTS

1. Take the most recent version of the tree, with every level and every point, at whatever depth it has. Do not shorten, merge or reword it.
2. If the notebook above is `none`, create it first, as /english-coach:save describes (publish the page source, declare `{"db": {}, "tts": {}}`, write the slug and url file).
3. The talk is the document `talks/<id>`: id is the title (the argument, or a short title for the main claim) in lowercase, with every run of characters other than a–z and 0–9 replaced by `-`. Fields: `title`, `claim` (the main claim, one sentence), `outline` (the tree as plain text, one point per line, two spaces of indent per level, no tree glyphs or bullets), `updated` (today, YYYY-MM-DD, local date).
4. db_get it first. If it exists, `update` it with ifVersion, replacing `title`, `claim`, `outline` and `updated` and keeping `speech` and `presentedOutline`; if it does not, `set` it.
5. Reply with one line: the talk's title, how many points it has, and the notebook url with `#talks` at the end.
