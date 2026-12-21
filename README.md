# english-coach

A small Claude Code plugin for practising English while you work.

- **Coach** (`UserPromptSubmit`): Claude opens each reply with your sentences rewritten natively, then **English Expression** tables (meaning, why it fits, example), or just `✅` if your wording was already natural.
  Only your own words are judged (code, paths, URLs and pasted text are ignored).
  Prompts in your native language are translated into natural English in the same layout, and the tables explain
  each expression in your language. Replies end with **From my reply** tables for expressions Claude used.
  Skipped for `/` and `!` commands, very short prompts, and headless `claude -p` runs.
- **Voice** (`Stop`, async): speaks a 1–3 sentence English summary of the
  reply (never the correction block) (`claude -p --model haiku`), with Kokoro (`af_heart`). A new reply cuts off the previous one.
  On first use Kokoro installs itself in the background (`scripts/setup_voice.sh`: a Python 3.10–3.13 venv plus
  ~350 MB of model files in the plugin data dir); macOS `say` is used until it is ready.
  Log of what was spoken: `voice.log` in the plugin data dir.

Native language: on first use the coach asks for it. Set or change it with `/english-coach:language Korean`
(any language); `/english-coach:language` alone shows it. It is stored in `~/.claude/english-coach-language`.

Voice on/off: `/english-coach:voice off`, `/english-coach:voice on`, `/english-coach:voice status`, or just
`/english-coach:voice` to toggle. Turning it off also stops speech that is playing.
Under the hood it creates or deletes `~/.claude/voice-off`. The voice switch does not affect the written correction. To mute the coach: `touch ~/.claude/coach-off`
(delete the file to turn it back on).

Try it locally: `claude --plugin-dir ~/WorkingSpace/english-coach`. Tests: `bash tests/test_coach.sh`.
