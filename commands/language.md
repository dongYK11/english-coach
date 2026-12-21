---
description: Set your native language for the English coach (no argument shows it)
argument-hint: "<your native language, e.g. Korean>"
allowed-tools: Bash(/usr/bin/python3:*)
---
!`/usr/bin/python3 "${CLAUDE_PLUGIN_ROOT}/scripts/language.py" $ARGUMENTS`

Reply with exactly the line above and nothing else.
