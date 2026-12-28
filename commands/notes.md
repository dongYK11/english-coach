---
description: Show the link to your English notebook
allowed-tools: Bash(cat:*)
---
Notebook: !`cat ~/.claude/english-coach-notebook 2>/dev/null || echo none`

If the notebook above is `none`, reply: "You don't have a notebook yet. Save a word with /english-coach:save <expression> and it will be created." Otherwise reply with only its url.
