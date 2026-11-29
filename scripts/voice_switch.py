#!/usr/bin/env python3
"""Turn the spoken voice on or off: `voice_switch.py on|off|status` (no argument = toggle).

The switch is the mute file voice.py checks (~/.claude/voice-off). Turning it off also stops
whatever is being spoken right now. Prints one line for the user.
"""
import os
import signal
import sys

MUTE_FILE = os.path.expanduser("~/.claude/voice-off")
DATA = os.environ.get("CLAUDE_PLUGIN_DATA") or os.path.expanduser("~/.claude/english-coach")
PID_FILE = os.path.join(DATA, "voice.pgid")


def stop_speaking():
    try:
        with open(PID_FILE) as f:
            os.killpg(int(f.read().strip()), signal.SIGTERM)
    except (OSError, ValueError):
        pass


def main():
    arg = (sys.argv[1] if len(sys.argv) > 1 else "").strip().lower()
    muted = os.path.exists(MUTE_FILE)
    if arg in ("", "toggle"):
        arg = "on" if muted else "off"
    if arg == "off":
        open(MUTE_FILE, "a").close()
        stop_speaking()
        print("English coach voice: OFF")
    elif arg == "on":
        try:
            os.unlink(MUTE_FILE)
        except FileNotFoundError:
            pass
        print("English coach voice: ON")
    elif arg == "status":
        print("English coach voice: " + ("OFF" if muted else "ON"))
    else:
        print(f"Unknown option {arg!r}. Use: on, off, status (or nothing to toggle).")


if __name__ == "__main__":
    main()
