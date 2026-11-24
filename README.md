# english-coach

A small Claude Code plugin for practising English while you work.

- **Coach** (`UserPromptSubmit`): Claude opens each reply with one line — `✏️ <native version> — <reason>`, or `✅`
  if your wording was already natural. Only your own words are judged (code, paths, URLs and pasted text are ignored).
  Skipped for `/` and `!` commands, mostly non-Latin prompts, very short prompts, and headless `claude -p` runs.
- **Voice** (`Stop`, async): speaks the corrected sentence (slower), then a 1–3 sentence English summary of the
  reply (`claude -p --model haiku`), with Kokoro (`af_heart`). A new reply cuts off the previous one.
  On first use Kokoro installs itself in the background (`scripts/setup_voice.sh`: a Python 3.10–3.13 venv plus
  ~350 MB of model files in the plugin data dir); macOS `say` is used until it is ready.
  Log of what was spoken: `voice.log` in the plugin data dir.

Mute: `touch ~/.claude/coach-off` or `touch ~/.claude/voice-off` (delete the file to turn it back on).

Try it locally: `claude --plugin-dir ~/WorkingSpace/english-coach`. Tests: `bash tests/test_coach.sh`.
