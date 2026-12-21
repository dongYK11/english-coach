#!/usr/bin/env python3
"""Set the user's native language for the coach: `language.py <language>` (no argument = show it).

The setting is one line in ~/.claude/english-coach-language. Prints one line for the user.
"""
import os
import sys

LANG_FILE = os.path.expanduser("~/.claude/english-coach-language")


def read_language():
    try:
        with open(LANG_FILE, encoding="utf-8") as f:
            return f.read().strip()
    except OSError:
        return ""


def main():
    arg = " ".join(sys.argv[1:]).strip()
    if not arg:
        lang = read_language()
        print(f"English coach native language: {lang}" if lang
              else "No native language set. Use: /english-coach:language <your language>")
        return
    lang = arg[:40].strip().title()
    os.makedirs(os.path.dirname(LANG_FILE), exist_ok=True)
    with open(LANG_FILE, "w", encoding="utf-8") as f:
        f.write(lang + "\n")
    print(f"English coach native language set to {lang}. Corrections will explain English in {lang}.")


if __name__ == "__main__":
    main()
