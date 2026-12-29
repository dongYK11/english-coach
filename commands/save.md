---
description: Save expressions to the user's English notebook. Use when they ask to save a word, expression or table (no argument saves every table from the last reply)
argument-hint: "[expression, e.g. clear the air]"
allowed-tools: Bash(cat:*)
---
Notebook: !`cat ~/.claude/english-coach-notebook 2>/dev/null || echo none`
Native language: !`cat ~/.claude/english-coach-language 2>/dev/null || echo Korean`

!`cat "${CLAUDE_PLUGIN_ROOT}/notebook/SCHEMA.md"`

---
Save to the notebook: $ARGUMENTS (if empty: every expression with a table in your last reply).

For each expression, take its most recent English Expression or From my reply table in this conversation, or
write one now, and fill in the rows the compact chat table leaves out (origin, synonyms, antonym). Write it as
`words/<id>` following the schema above, creating the notebook first if it is `none`.

Reply with one line per expression (saved, examples added, new sense added, or already there) and the notebook's url.
