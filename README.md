# english-coach

A small Claude Code plugin for practising English while you work.

- **Coach** (`UserPromptSubmit`): Claude opens each reply with your sentences rewritten natively, then compact **English Expression** tables (meaning, the meaning in your language in general and in this sentence, general examples, the sentence it came from, an example with the same meaning), or just `✅` if your wording was already natural.
  Only your own words are judged (code, paths, URLs and pasted text are ignored).
  Prompts in your native language are translated into natural English in the same layout, and the tables explain
  each expression in your language. Replies end with **From my reply** tables for expressions Claude used.
  Skipped for `/` and `!` commands, very short prompts, and headless `claude -p` runs.
  Works wherever Claude Code runs interactively: the terminal, the desktop app and IDE extensions.

Native language: on first use the coach asks for it. Set or change it with `/english-coach:language Korean`
(any language); `/english-coach:language` alone shows it. It is stored in `~/.claude/english-coach-language`.

Notebook: `/english-coach:save <expression>` (or just ask to save a word) adds its full table (with origin, synonyms and antonym) to your own
**My English notebook** page on claude.ai, which updates live and works on your phone: search, type filters, a listen
button and a review mode. With no argument it saves every table from the last reply. The first save creates the
page (it needs the claude.ai artifact tools; without them entries go to `~/.claude/english-coach-notes.jsonl`).
`/english-coach:notes` shows its link.

Talks: build a claim tree with Claude at any depth, then `/english-coach:tree [title]` (or "save this tree") keeps it
in the notebook's **Talks** tab, where you can also edit it as an indented outline. When it's done, say "the tree is
ready" or run `/english-coach:present`: Claude writes what to say for every point in natural spoken English, shown beside the tree with the same indentation, and as slides.

To mute the coach: `touch ~/.claude/coach-off`
(delete the file to turn it back on).

Try it locally: `claude --plugin-dir ~/WorkingSpace/english-coach`. Tests: `bash tests/test_coach.sh` and `node tests/test_notebook.js`. The notebook data format: `notebook/SCHEMA.md`.
