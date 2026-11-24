# english-coach

A small Claude Code plugin for practising English while you work.

- **Coach** (`UserPromptSubmit`): Claude opens each reply with one line — `✏️ <native version> — <reason>`, or `✅`
  if your wording was already natural. Only your own words are judged (code, paths, URLs and pasted text are ignored).
  Skipped for `/` and `!` commands, mostly non-Latin prompts, very short prompts, and headless `claude -p` runs.
- **Voice** (`Stop`, planned): a short spoken English summary of each reply.

Mute the coach: `touch ~/.claude/coach-off` (delete the file to turn it back on).

Try it locally: `claude --plugin-dir ~/WorkingSpace/english-coach`. Tests: `bash tests/test_coach.sh`.
