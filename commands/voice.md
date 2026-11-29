---
description: Turn the English coach voice on or off (on | off | status; no argument toggles)
argument-hint: "[on|off|status]"
allowed-tools: Bash(/usr/bin/python3:*)
---
!`/usr/bin/python3 "${CLAUDE_PLUGIN_ROOT}/scripts/voice_switch.py" $ARGUMENTS`

Reply with exactly the line above and nothing else.
