---
description: Turn a talk's claim tree into a presentation in natural spoken English. Use when the user says the tree is ready
argument-hint: "[talk title]"
allowed-tools: Bash(cat:*)
---
Notebook: !`cat ~/.claude/english-coach-notebook 2>/dev/null || echo none`

!`cat "${CLAUDE_PLUGIN_ROOT}/notebook/SCHEMA.md"`

---
The user says this talk's tree is ready: $ARGUMENTS (if empty, the talk from this conversation, or the most recently updated one).

1. If the tree in this conversation is newer than the saved one, save it first, as for /english-coach:tree.
2. Read `talks/<id>` (db_list `talks` to find it if needed) and its `outline`.
3. Write `speech` as the schema says: one row per outline line, same order and depth, so the spoken text follows
   the tree. `say` is what the user would say aloud for that point: natural spoken English a native speaker would
   use in a meeting, one to three sentences, with a transition where a new branch starts. The main claim's row
   opens with a one-breath summary of the branches; the Closing row says what the audience should decide or
   remember. Mark useful expressions in `say` with **double asterisks**.
4. Update the talk with `speech`, `presentedOutline` and `updated`.

Reply briefly: the main branches as a short list, a compact English Expression table for each marked expression,
and the notebook url with `#talks` at the end. Do not paste the speech: the page shows it beside the tree. Offer
to save the expressions to the notebook.
