# english-coach — plan (draft, 2026-11-23)

A small standalone Claude Code plugin, installed at **user scope** (every project), independent of agentic-blueprint.
Two features: an English coach on each prompt, and a spoken English summary of each reply.

Evidence tags: **[measured]** run on this Mac · **[read]** official docs (code.claude.com/docs/en/hooks, /plugins,
/plugins-reference, /skills) · **[UNVERIFIED]** not checked yet.

## Decisions (made with the developer)
- Packaging: a separate plugin, not part of agentic-blueprint, not a skill (skill hooks only run after the skill is
  invoked, per session [read]).
- Scope: user scope → all projects [read: "User scope: enabled for you in every project on this computer"].
- Voice language: **English only** (summary always written in English; doubles as listening practice).
- Voice pipeline from the start: summarizer + Kokoro (reading the first paragraph would not cover the whole reply).
- Coach strictness: real errors AND non-native-sounding phrasing.
- When the coach rewrites a prompt (✏️), the corrected sentence is spoken separately, before the summary.

## Feature A — coach (`UserPromptSubmit`, type `command`)
- Input on stdin includes `prompt` [read][measured].
- Output `hookSpecificOutput.additionalContext` → injected into the model's context, NOT shown in the transcript [read][measured].
- Instruction injected: begin the reply with ONE line — `✏️ <natural native version> — <short reason>`, or `✅` if natural.
  Judge only the user's own wording (ignore pasted text, code, paths, commands).
- Skip (exit 0, print nothing): `/` or `!` commands, prompts that are mostly non-Latin (Korean), very short prompts,
  pasted-only messages, mute file `~/.claude/coach-off`, and non-interactive runs (see Guards).
- A first version was built and pipe-tested, then reverted at the developer's request [measured].

## Feature B — voice (`Stop`, type `command`, `"async": true`)
- `Stop` fires only for the main agent, every turn end; not on user interrupt [read]. Subagents fire `SubagentStop`
  instead [read][measured: an Explore subagent logged only SubagentStop].
- Input includes `last_assistant_message` [read][measured] → no transcript parsing needed.
- `"async": true` runs the hook in the background (command hooks only) [read]. Default command timeout 600 s [read].
- Never exit 2 / never `decision: "block"` — on Stop that makes Claude keep working [read].
- Worker steps:
  1. If the first line starts with `✏️`, take the corrected sentence (text before ` — `) and speak it first, slower.
     Do NOT pass it through the summarizer (it must not be rewritten).
  2. Summarize the rest: `claude -p --model haiku` → "1–3 spoken English sentences, no code, paths or tables".
     Works with no API key, ~1–2 s [measured].
  3. Speak with Kokoro; kill any audio still playing from the previous reply first.
- Fallback when Kokoro/summarizer fails: macOS `say` (English voice) [measured: voices installed].

## Kokoro facts
- Kokoro has **no Korean** voice (en-US, en-GB, ja, zh, es, fr, hi, it, pt-BR) [read: hexgrad/Kokoro-82M VOICES.md].
- `kokoro` needs Python 3.10–3.12 (+torch); `kokoro-onnx` 0.6.1 needs 3.10–3.13, no torch [read: PyPI].
- System python3 is 3.9.6; Homebrew `python3.13` exists [measured] → venv on 3.13 + `kokoro-onnx`.
- Files from github.com/thewh1teagle/kokoro-onnx releases `model-files-v1.0`: int8 92 MB, fp16 177 MB, full 325 MB,
  voices 28 MB [measured]. Default: full. All synthesize 9 s of audio in 1.3–2.2 s on this Mac [measured].
- No Homebrew espeak needed: kokoro-onnx pulls `espeakng-loader` from pip [measured]. Setup (venv + download) ~10 s [measured].
- Summarizer `claude -p --model haiku` with no tools/settings/MCP/session: ~3.2 s [measured].
- Keep the venv and model under `${CLAUDE_PLUGIN_DATA}`, not `${CLAUDE_PLUGIN_ROOT}` (ROOT changes on update) [read].

## Guards
- `claude -p` (headless) DOES fire `UserPromptSubmit` and `Stop` [measured].
- A Stop hook that calls `claude -p` recurses: depth 0→1→2 was logged before a test cap stopped it [measured].
- Guard 1: act only when `CLAUDE_CODE_ENTRYPOINT == "cli"` (interactive = `cli`, `claude -p` = `sdk-cli`; a child
  `claude -p` gets `sdk-cli` even when launched from a `cli` shell) [measured]. Not documented → may change.
- Guard 2 (our own, stable): the worker runs the summarizer with `ENGLISH_COACH_WORKER=1`; both hooks exit at once
  when it is set.
- Mute: `~/.claude/coach-off`, `~/.claude/voice-off` (plus `/coach-off`, `/voice-off` skills, optional).
- Hooks always exit 0 and print nothing except the coach's JSON.

## Open / to measure
- Behaviour on `/loop` self-wakeup turns (Stop fires each turn → repeated speech?) [UNVERIFIED].
- The main session's own `Stop` was not captured in the probe (hooks were removed before the turn ended);
  documented [read], measured only under `claude -p`.
- Plugin layout: `.claude-plugin/plugin.json` + `hooks/hooks.json`; `${CLAUDE_PLUGIN_ROOT}` usable in hook
  commands [read].

## Status (2026-11-23)
- Step 1 done (02a5066); coach tested interactively. Step 2 done (a5072bc); voice pipe-tested, interactive check pending.
- Step 3 done: local marketplace `english-coach`, installed at user scope, read live from this folder.

## Steps
1. `git init`; plugin skeleton; coach hook; test with `claude --plugin-dir ~/WorkingSpace/english-coach`.
2. Kokoro setup script (venv in plugin data dir); voice worker; test.
3. Local marketplace + `/plugin install` at user scope.
4. (Optional) push to GitHub.
