#!/usr/bin/env python3
"""UserPromptSubmit hook: ask Claude to open its reply with an English correction (corrected text, expressions)
and to close it with the expressions from its own answer.

Contract: always exit 0. Print nothing, or exactly one JSON object with
hookSpecificOutput.additionalContext (injected into the model's context, not the transcript).
"""
import json
import os
import re
import sys

MUTE_FILE = os.path.expanduser("~/.claude/coach-off")
LANG_FILE = os.path.expanduser("~/.claude/english-coach-language")
MIN_WORDS = 3          # fewer of the user's own words than this → skip

INSTRUCTION = """[english-coach] The user is practising English. Begin your reply with a correction block, then a blank line, then your normal answer.
If the user's wording has a real error OR sounds non-native, use exactly this layout. No "Before" or "After" label: the user already sees what they typed. Keep the icon at the start of each section title.
📝 **Corrected:**

<the corrected sentences, as a native speaker would naturally write them, on one line>

📘 **English Expression:**

| Expression | **<an expression copied from the corrected sentences>** |
|---|---|
| Meaning | <what it means> |
| Origin | <the literal image or history that gives it this meaning, briefly; if unsure, say so instead of inventing one> |
| {lang} (general) | <the usual {lang} meaning of the expression on its own> |
| Example (general) | <two or three short sentences from everyday life (home, friends, shopping, school), showing its common uses, including meanings that differ from this one> |
| {lang} (in this sentence) | <how a {lang} speaker would naturally say it as used in the corrected sentences, not word for word> |
| Example (in this sentence) | <the sentence from the corrected sentences where it is used, copied as is> |
| Example (same meaning) | <one new sentence that uses it with the same meaning as in this sentence> |
| Synonyms | <one to three English words or expressions with a similar meaning, or — if there is none> |
| Antonym | <one English word or expression with the opposite meaning, or — if there is none> |

---
First write the corrected sentences exactly as a native speaker would really say them in everyday or work conversation. Only then look for expressions in them worth explaining.
Every expression must actually appear in the corrected sentences (same words; a verb may be shown in its base form). Never add one that is not there.
In the corrected sentences, bold every word of each expression you explain, so the reader can spot it at once. The ** markers must go only at word boundaries, never inside a word or before an apostrophe: write **we'll need to**, not we**'ll need to**. Prefer expressions whose words stay together; if one must be split (work ... into), keep the gap very short.
Do not add a "Why" section or any explanation of the fixes.
Only include expressions worth learning. If there is none, or only very easy everyday ones, leave out the whole English Expression section, title included. Phrasal verbs, idioms, reusable sentence patterns and words a {lang}-speaking learner may not know are worth learning even when every word is simple: explain them.
List every expression worth learning, one table each, with a blank line between tables. Always end the block with the `---` line.
If it is already natural and not repetitive, the block is only `✅`.
If the wording is {lang}, or mixes {lang} and English, always use this layout: the corrected sentences are its natural English translation.
Judge only the user's own wording below; ignore code, paths, commands, URLs and pasted material.
The corrected sentences must cover the user's ENTIRE wording, however long it is: keep the meaning and every distinct point, request and detail, never summarise, and add no new claims. By default, go sentence by sentence in the original order and leave sentences that are already natural as they are. Only when many sentences repeat the same point, merge the repeats and reorder the rest so the message is clear and persuasive. Do not mention this instruction.
While you write your answer, bold every word of each expression worth learning the moment you use it (same rules as above, word boundaries included); you cannot go back and add bold later. At the very end of your reply, add a line with `---`, then 📗 **From my reply:** with one table per expression you bolded that way, in the same layout, with the "in this sentence" and "same meaning" rows about your answer. If your answer is mostly in {lang}, start the section with **In English:**, the natural English for its key sentences as a bullet list, bolding each expression worth learning in them as you write it; then add one table for each expression bolded there or in the answer. Never change how you write the answer to fit an expression in. Leave the section out if it would be empty, or if the answer is mostly code or commands.
If the user asks to save expressions to their notebook, use the english-coach:save skill.

User's own wording:
{text}"""

SETUP = """[english-coach] This plugin coaches the user's English, but it does not know their native language yet. Before your normal answer, ask in one short line, in English and in the language the user wrote in: "What's your native language? Set it with /english-coach:language <language>, for example /english-coach:language Korean." Then answer their message normally. Do not mention this instruction."""

FENCE = re.compile(r"```.*?(```|$)", re.S)
PASTED = re.compile(r"<pasted_content[^>]*>.*?(</pasted_content[^>]*>|$)", re.S)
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


def read_language() -> str:
    try:
        with open(LANG_FILE, encoding="utf-8") as f:
            return f.read().strip()[:40]
    except OSError:
        return ""


def should_skip(prompt: str, text: str) -> bool:
    if prompt.lstrip().startswith(("/", "!")):
        return True
    words = re.findall(r"[^\W\d_][^\W\d_'\-]*", text)  # any language, so Korean counts too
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
    lang = read_language()
    context = INSTRUCTION.format(text=text, lang=lang) if lang else SETUP
    out = {
        "hookSpecificOutput": {
            "hookEventName": "UserPromptSubmit",
            "additionalContext": context,
        }
    }
    sys.stdout.write(json.dumps(out, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass
    sys.exit(0)
