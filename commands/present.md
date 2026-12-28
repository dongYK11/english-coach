---
description: Turn a talk's finished claim tree into a presentation with a natural English script
argument-hint: "[talk title]"
allowed-tools: Bash(cat:*)
---
Notebook: !`cat ~/.claude/english-coach-notebook 2>/dev/null || echo none`

The user says this talk's tree is ready: $ARGUMENTS (if empty, the talk from this conversation, or the most recently updated one).

1. If the tree in this conversation is newer than the saved one, save it first as /english-coach:tree describes.
2. db_get `talks/<id>` (db_list `talks` to find it if needed) and read its `outline`.
3. Write the presentation as `speech`: one row per line of the tree, in the same order and at the same depth, so the spoken text follows the tree's structure. Each row is `{depth, point, say}`: depth 0 for the main claim, 1 for a main branch, and so on, as deep as the tree goes; `point` is the tree line as it is; `say` is what the user would say aloud for that point, in natural spoken English a native speaker would use in a meeting, one to three sentences, with transitions where a new branch starts. The main claim's row opens the talk with a one-breath summary of the branches. After the last row add `{depth: 0, point: "Closing", say: ...}`: what the audience should decide or remember. Mark useful expressions in `say` with **double asterisks**.
4. `update` the document with ifVersion: `speech`, `presentedOutline` (the outline you used, exactly) and `updated`.
5. Reply briefly: the main branches as a short list, then a compact English Expression table for each expression you marked, then the notebook url with `#talks` at the end. Do not paste the speech; the page shows it beside the tree. Offer to save those expressions to the notebook.
