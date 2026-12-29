---
description: Save a claim tree to the Talks tab of the user's notebook. While building a tree of claims with the user, show the whole tree each time and keep every level they add, at any depth; use this when they ask to save it
argument-hint: "[talk title]"
allowed-tools: Bash(cat:*)
---
Notebook: !`cat ~/.claude/english-coach-notebook 2>/dev/null || echo none`

!`cat "${CLAUDE_PLUGIN_ROOT}/notebook/SCHEMA.md"`

---
Save the latest claim tree in this conversation as a talk: $ARGUMENTS (if empty, a short title for its main claim).

Take the most recent version of the tree, every level and every point, without shortening, merging or
rewording it. Write it as `talks/<id>` following the schema above, creating the notebook first if it is `none`.

Reply with one line: the talk's title, how many points it has, and the notebook url with `#talks` at the end.
