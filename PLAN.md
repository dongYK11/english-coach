# english-coach — design notes

A standalone Claude Code plugin, installed at user scope, independent of agentic-blueprint. This file keeps the
decisions and facts that still apply; earlier plans (the voice summary, removed 2026-12-28) live in git history.

Evidence tags: **[measured]** run on this Mac · **[read]** official docs (code.claude.com/docs/en/hooks, /plugins,
/plugins-reference, /skills) · **[UNVERIFIED]** not checked yet.

## Decisions (made with the developer)
- Packaging: a separate plugin, not part of agentic-blueprint, not a skill (skill hooks only run after the skill is
  invoked, per session [read]).
- Scope: user scope → all projects [read].
- Coach strictness: real errors AND non-native-sounding phrasing.
- Chat tables are compact; the notebook keeps the full table (adds origin, synonyms, antonym).
- Each user's native language is asked once and stored in `~/.claude/english-coach-language`.
- The notebook is a claude.ai artifact with a database, private to its owner, one per user, so it works on a phone
  and updates live. Its data format is defined once, in `notebook/SCHEMA.md`.

## Coach (`UserPromptSubmit`, type `command`)
- Input on stdin includes `prompt` [read][measured].
- Output `hookSpecificOutput.additionalContext` is injected into the model's context, not shown in the
  transcript [read][measured].
- The instruction is for coaching only; command hints live in each command's description, which Claude sees anyway.
- Skip (exit 0, print nothing): `/` or `!` commands, very short prompts, pasted-only messages, the mute file
  `~/.claude/coach-off`, and headless runs (see Guards).

## Guards
- `claude -p` (headless) DOES fire `UserPromptSubmit` [measured].
- Headless runs report `CLAUDE_CODE_ENTRYPOINT` = `sdk-cli`, interactive terminal runs `cli` [measured]; the
  coach skips any entrypoint starting with `sdk`, so the desktop app and IDE extensions are coached. Not
  documented, so it may change.
- Hooks always exit 0 and print nothing except the coach's JSON.

## Notebook (`notebook/`)
- `index.html` (the page), `lib.js` (pure helpers, tested by `tests/test_notebook.js`), `SCHEMA.md` (the data).
- Commands `save`, `tree` and `present` include `SCHEMA.md`, so the format is written in one place.

## Tests
- `bash tests/test_coach.sh` (the hook) and `node tests/test_notebook.js` (the page helpers).
