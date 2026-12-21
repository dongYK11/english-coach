#!/usr/bin/env bash
# Pipe-tests for scripts/coach.py. Run: bash tests/test_coach.sh
set -u
HOOK="$(cd "$(dirname "$0")/.." && pwd)/scripts/coach.py"
pass=0; fail=0
run() { # run <expect: fire|skip> <name> <prompt> [env...]
  local expect=$1 name=$2 prompt=$3; shift 3
  local out rc
  out=$(jq -n --arg p "$prompt" '{prompt:$p, hook_event_name:"UserPromptSubmit"}' \
        | env -u ENGLISH_COACH_WORKER CLAUDE_CODE_ENTRYPOINT=cli HOME="$TMPHOME" "$@" /usr/bin/python3 "$HOOK")
  rc=$?
  local got=skip
  [ -n "$out" ] && got=fire
  if [ "$rc" -eq 0 ] && [ "$got" = "$expect" ] && { [ "$got" = skip ] || echo "$out" | jq -e '.hookSpecificOutput.additionalContext' >/dev/null; }; then
    pass=$((pass+1)); echo "ok   $name"
  else
    fail=$((fail+1)); echo "FAIL $name (expected $expect, got $got, rc=$rc)"; echo "$out"
  fi
}
TMPHOME=$(mktemp -d); mkdir -p "$TMPHOME/.claude"
# No native language set yet: the coach asks for it instead of coaching.
out=$(jq -n '{prompt:"Read PLAN.md and start step 1"}' | env -u ENGLISH_COACH_WORKER CLAUDE_CODE_ENTRYPOINT=cli HOME="$TMPHOME" /usr/bin/python3 "$HOOK")
if echo "$out" | jq -r '.hookSpecificOutput.additionalContext' | grep -q "/english-coach:language"; then pass=$((pass+1)); echo "ok   asks native language"; else fail=$((fail+1)); echo "FAIL asks native language"; fi
HOME="$TMPHOME" /usr/bin/python3 "$(dirname "$HOOK")/language.py" spanish >/dev/null
out=$(jq -n '{prompt:"Read PLAN.md and start step 1"}' | env -u ENGLISH_COACH_WORKER CLAUDE_CODE_ENTRYPOINT=cli HOME="$TMPHOME" /usr/bin/python3 "$HOOK")
ctx=$(echo "$out" | jq -r '.hookSpecificOutput.additionalContext')
if echo "$ctx" | grep -q "Spanish (general)" && ! echo "$ctx" | grep -q "Korean"; then pass=$((pass+1)); echo "ok   uses native language"; else fail=$((fail+1)); echo "FAIL uses native language"; fi
run fire "plain English"        "Read PLAN.md and start the step 1 please"
run fire "words after a paste"  $'<pasted_content id="a1">\nfoo\n</pasted_content id="a1">\n\nWhy this is not work?'
run skip "slash command"        "/plugin install foo bar baz"
run skip "bang command"         "! git status and more words"
run fire "Korean"               "플랜 파일을 읽고 1단계를 시작해줘"
run skip "short Korean"         "그렇게 해줘"
run skip "too short"            "yes do"
run skip "code only"            $'```\nfoo bar baz qux\n```'
run skip "path + url only"      "/Users/x/a.md https://example.com/a"
run fire "prose around code"    $'Why this code is not work?\n```\nfoo()\n```'
run skip "worker guard"         "Read PLAN.md and start step 1" ENGLISH_COACH_WORKER=1
run skip "headless guard"       "Read PLAN.md and start step 1" CLAUDE_CODE_ENTRYPOINT=sdk-cli
# A long prompt must reach the model in full (every sentence), not truncated.
long=""; for i in $(seq 1 12); do long="$long This is sentence number $i of a long prompt."; done
out=$(jq -n --arg p "$long" '{prompt:$p}' | env -u ENGLISH_COACH_WORKER CLAUDE_CODE_ENTRYPOINT=cli HOME="$TMPHOME" /usr/bin/python3 "$HOOK")
if echo "$out" | jq -r '.hookSpecificOutput.additionalContext' | grep -q "sentence number 12 of" \
   && echo "$out" | grep -q "ENTIRE wording" && echo "$out" | grep -q "From my reply"; then pass=$((pass+1)); echo "ok   long prompt kept whole"; else fail=$((fail+1)); echo "FAIL long prompt kept whole"; fi
touch "$TMPHOME/.claude/coach-off"
run skip "mute file"            "Read PLAN.md and start step 1"
rm -rf "$TMPHOME"
# Garbage stdin must still exit 0 silently.
out=$(echo "not json" | CLAUDE_CODE_ENTRYPOINT=cli /usr/bin/python3 "$HOOK"); rc=$?
if [ $rc -eq 0 ] && [ -z "$out" ]; then pass=$((pass+1)); echo "ok   bad stdin"; else fail=$((fail+1)); echo "FAIL bad stdin"; fi
# The voice must skip the whole correction block and read only the reply.
if /usr/bin/python3 - "$(dirname "$HOOK")" <<'PY'
import sys; sys.dont_write_bytecode = True; sys.path.insert(0, sys.argv[1])
from voice import reply_only, is_short_plain
assert is_short_plain("Done.") and not is_short_plain("커밋하고 push했어요.")
block = "\n".join(["📝 **Corrected:**", "", "I go home.", "", "💡 **Why:**", "", "| a | b |", "|---|---|", "",
                   "📘 **English Expression:**", "", "| Expression | **head home** |", "|---|---|", "", "---"])
assert reply_only(block + "\n\nDone.\nMore.") == "Done.\nMore."
assert reply_only(block) == ""
assert reply_only("📝 **Corrected:**\n\nI go home.\n\n---\n\nDone.") == "Done."
assert reply_only("✅\n\nDone.") == "Done."
assert reply_only("Done.") == "Done."
tail = "\n".join(["", "---", "", "📗 **From my reply:**", "", "| Expression | **count on** |", "|---|---|"])
assert reply_only(block + "\n\nDone.\nMore." + tail) == "Done.\nMore."
assert reply_only("✅\n\nDone." + tail) == "Done."
assert reply_only("Done." + tail) == "Done."
PY
then pass=$((pass+1)); echo "ok   voice skips the correction"; else fail=$((fail+1)); echo "FAIL voice skips the correction"; fi
echo "$pass passed, $fail failed"; [ "$fail" -eq 0 ]
