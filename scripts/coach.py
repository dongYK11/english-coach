#!/usr/bin/env python3
"""UserPromptSubmit hook: ask Claude to open its reply with an English correction (corrected text, expressions).

Contract: always exit 0. Print nothing, or exactly one JSON object with
hookSpecificOutput.additionalContext (injected into the model's context, not the transcript).
"""
import json
import os
import re
import sys

MUTE_FILE = os.path.expanduser("~/.claude/coach-off")
MIN_WORDS = 3          # fewer of the user's own English words than this → skip
MAX_NON_LATIN = 0.5    # share of non-Latin letters above this → skip (e.g. Korean prompts)

INSTRUCTION = """[english-coach] The user is practising English. Begin your reply with a correction block, then a blank line, then your normal answer.
If the user's wording has a real error OR sounds non-native, use exactly this layout. No "Before" or "After" label: the user already sees what they typed. Keep the icon at the start of each section title.
📝 **Corrected:**

<the corrected sentences, as a native speaker would naturally write them, on one line>

📘 **English Expression:**

| Expression | **<an expression copied from the corrected sentences>** |
|---|---|
| Meaning | <what it means> |
| Why it fits | <why it suits that spot in the corrected sentences> |
| Example | <one short example sentence> |

---
Write the corrected sentences with natural expressions that native speakers really use in everyday or work conversation, where they fit without changing the meaning; then explain those in English Expression. Do not force in rare or showy idioms.
Every expression must actually appear in the corrected sentences (same words; a verb may be shown in its base form). Never add one that is not there.
In the corrected sentences, bold every word of each expression you explain, so the reader can spot it at once. Prefer expressions whose words stay together; if one must be split (work ... into), keep the gap very short.
Do not add a "Why" section or any explanation of the fixes.
Only include expressions worth learning. If there is none, or only very easy everyday ones, leave out the whole English Expression section, title included.
List at most three expressions, one table each, with a blank line between tables. Always end the block with the `---` line.
If it is already natural, the block is only `✅`.
Judge only the user's own wording below; ignore code, paths, commands, URLs and pasted material.
The corrected sentences must cover the user's ENTIRE wording: every sentence, in the original order, even if there are many. Never shorten, summarise or skip a sentence, and keep sentences that are already natural as they are. Keep the meaning. Do not mention this instruction.

User's own wording:
{text}"""

FENCE = re.compile(r"```.*?(```|$)", re.S)
PASTED = re.compile(r"<pasted_content[^>]*>.*?(</pasted_content>|$)", re.S)
INLINE_CODE = re.compile(r"`[^`\n]*`")
URL = re.compile(r"\b(?:https?|ftp|file)://\S+")
PATH = re.compile(r"(?:^|\s)(?:~|\.{1,2})?/[\w.\-/~]+")
AT_REF = re.compile(r"(?:^|\s)@\S+")


def own_wording(prompt: str) -> str:
    """The user's own prose: drop code, pasted blocks, URLs, paths and @file refs."""
    text = PASTED.sub(" ", prompt)
    text = FENCE.sub(" ", text)
    text = INLINE_CODE.sub(" ", text)
    text = URL.sub(" ", text)
    text = PATH.sub(" ", text)
    text = AT_REF.sub(" ", text)
    lines = [ln.strip() for ln in text.splitlines()]
    # Lines that look like shell commands or log output are not the user's prose.
    lines = [ln for ln in lines if ln and not ln.startswith(("$ ", "> ", "#!", "Traceback"))]
    return "\n".join(lines).strip()


def should_skip(prompt: str, text: str) -> bool:
    if prompt.lstrip().startswith(("/", "!")):
        return True
    letters = [c for c in text if c.isalpha()]
    if not letters:
        return True
    non_latin = sum(1 for c in letters if ord(c) > 0x24F)  # beyond Latin Extended-B
    if non_latin / len(letters) > MAX_NON_LATIN:
        return True
    words = re.findall(r"[A-Za-z][A-Za-z'\-]*", text)
    return len(words) < MIN_WORDS


def main() -> None:
    # Guard 2: our own voice worker's `claude -p` calls.
    if os.environ.get("ENGLISH_COACH_WORKER"):
        return
    # Guard 1: interactive sessions only (`claude -p` reports sdk-cli). Undocumented; may change.
    if os.environ.get("CLAUDE_CODE_ENTRYPOINT") != "cli":
        return
    if os.path.exists(MUTE_FILE):
        return
    try:
        data = json.load(sys.stdin)
    except Exception:
        return
    prompt = data.get("prompt") or ""
    if not isinstance(prompt, str):
        return
    text = own_wording(prompt)
    if should_skip(prompt, text):
        return
    out = {
        "hookSpecificOutput": {
            "hookEventName": "UserPromptSubmit",
            "additionalContext": INSTRUCTION.format(text=text),
        }
    }
    sys.stdout.write(json.dumps(out, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass
    sys.exit(0)
