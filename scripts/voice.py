#!/usr/bin/env python3
"""Stop hook (async): speak a short English summary of the reply.

Runs on the system python (stdlib only). Kokoro runs in its own venv via tts.py; when that is
missing, setup_voice.sh is started in the background once and macOS `say` is used meanwhile.
Contract: always exit 0, print nothing, never block.
"""
import json
import os
import re
import signal
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.environ.get("CLAUDE_PLUGIN_DATA") or os.path.expanduser("~/.claude/english-coach")
MUTE_FILE = os.path.expanduser("~/.claude/voice-off")
PID_FILE = os.path.join(DATA, "voice.pgid")
LOG_FILE = os.path.join(DATA, "voice.log")
READY = os.path.join(DATA, "ready")          # written by setup_voice.sh on success
SETUP_LOCK = os.path.join(DATA, "setup.lock")
VENV_PY = os.path.join(DATA, "venv", "bin", "python")

VOICE = os.environ.get("ENGLISH_COACH_VOICE", "af_heart")
SAY_VOICE = "Samantha"
SUMMARY_SPEED = 1.0
VOLUME = os.environ.get("ENGLISH_COACH_VOLUME", "1.5")  # afplay -v: 1 = the file as written
SHORT_REPLY = 200        # chars: shorter plain replies are spoken as-is, no summarizer
MAX_INPUT = 12000        # chars of the reply sent to the summarizer

SUMMARY_PROMPT = (
    "You turn an AI coding assistant's reply into 1-3 short spoken English sentences for the user "
    "to hear. Plain speech only: no code, file paths, URLs, markdown, lists or tables. Say what was "
    "done or found, and any question the user must answer. Always write in English, even when the "
    "reply is in Korean or another language: translate it. Output only the sentences."
)
MAX_NON_LATIN = 0.2      # the English voice must never read text with more non-Latin letters than this


def log(msg):
    try:
        with open(LOG_FILE, "a") as f:
            f.write(time.strftime("%Y-%m-%d %H:%M:%S ") + msg + "\n")
    except Exception:
        pass


def take_over_audio():
    """Stop whatever the previous reply's worker is still saying, and claim the audio."""
    os.setpgrp()  # our children (claude -p, tts, afplay, say) share our process group
    try:
        with open(PID_FILE) as f:
            old = int(f.read().strip())
        if old != os.getpgrp():
            os.killpg(old, signal.SIGTERM)
    except (OSError, ValueError):
        pass
    with open(PID_FILE, "w") as f:
        f.write(str(os.getpgrp()))
    # When a newer reply kills us, still run `finally` blocks (they delete our temp WAV).
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))
    # Any WAV left here belongs to a worker that is gone (e.g. killed mid-synthesis): delete it.
    for name in os.listdir(DATA):
        if name.startswith("say-") and name.endswith(".wav"):
            try:
                os.unlink(os.path.join(DATA, name))
            except OSError:
                pass


REPLY_EXPRESSIONS = re.compile(r"(?:📗\s*)?\**From my reply\**\s*:")


def reply_only(msg):
    """The reply without the coach's blocks, which are never read aloud.

    The opening block is: "Corrected:", the corrected sentences, optional expression
    tables, "---" (or a lone ✅). The closing block is "---", then "From my reply:" and
    its tables, to the end.
    """
    lines = [ln.strip() for ln in msg.strip().splitlines()]
    if not lines:
        return ""
    body = msg.strip().splitlines()
    if lines[0].startswith("✅") and len(lines[0]) <= 3:
        start = 1
    elif re.match(r"(?:📝\s*)?\**Corrected\**\s*:", lines[0]):
        start = lines.index("---") + 1 if "---" in lines else len(lines)
    else:
        start = 0
    end = next((i for i in range(start, len(lines)) if REPLY_EXPRESSIONS.match(lines[i])), len(lines))
    if end < len(lines):
        while end > start and lines[end - 1] in ("", "---"):
            end -= 1
    return "\n".join(body[start:end]).strip()


def plain(text):
    """Markdown → speakable text, for short replies spoken as-is."""
    text = re.sub(r"`([^`]*)`", r"\1", text)
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"[*_#>]+", "", text)
    return " ".join(text.split())


def is_short_plain(text):
    # Non-English text must go through the summarizer, which translates it.
    return len(text) <= SHORT_REPLY and "```" not in text and "|" not in text and is_english(text)


def is_english(text):
    letters = [c for c in text if c.isalpha()]
    return not letters or sum(ord(c) > 0x24F for c in letters) / len(letters) <= MAX_NON_LATIN


def start_summarizer():
    env = dict(os.environ, ENGLISH_COACH_WORKER="1")  # Guard 2: our hooks ignore this child
    cmd = ["claude", "-p", "--model", "haiku", "--system-prompt", SUMMARY_PROMPT,
           "--tools", "", "--strict-mcp-config", "--setting-sources", "",
           "--disable-slash-commands", "--no-session-persistence"]
    return subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                            stderr=subprocess.DEVNULL, env=env, text=True)


def kokoro_ready():
    return os.path.exists(READY) and os.path.exists(VENV_PY)


def ensure_setup():
    """Start setup_voice.sh in the background once; later replies pick Kokoro up."""
    if kokoro_ready() or os.path.exists(SETUP_LOCK):
        return
    log("kokoro missing; starting setup in the background")
    with open(os.path.join(DATA, "setup.log"), "a") as out:
        subprocess.Popen(["/bin/bash", os.path.join(HERE, "setup_voice.sh"), DATA],
                         stdout=out, stderr=out, stdin=subprocess.DEVNULL,
                         start_new_session=True)  # survives our process group being killed


def speak(text, speed):
    if not text:
        return
    if not is_english(text):
        log(f"skip non-English text: {text[:200]}")
        return
    log(f"speak ({'kokoro' if kokoro_ready() else 'say'}, x{speed}): {text}")
    if kokoro_ready():
        fd, wav = tempfile.mkstemp(prefix="say-", suffix=".wav", dir=DATA)
        os.close(fd)
        try:
            req = json.dumps({"text": text, "speed": speed, "voice": VOICE, "out": wav, "data": DATA})
            r = subprocess.run([VENV_PY, os.path.join(HERE, "tts.py")], input=req, text=True,
                               stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, timeout=120)
            if r.returncode == 0:
                subprocess.run(["afplay", "-v", VOLUME, wav])
                return
            log("tts failed: " + r.stderr.strip()[-500:])
        except Exception as e:
            log(f"tts error: {e!r}")
        finally:
            try:
                os.unlink(wav)
            except OSError:
                pass
    rate = str(int(175 * speed))
    if subprocess.run(["say", "-v", SAY_VOICE, "-r", rate, text]).returncode != 0:
        subprocess.run(["say", "-r", rate, text])


def main():
    if os.environ.get("ENGLISH_COACH_WORKER"):
        return
    if os.environ.get("CLAUDE_CODE_ENTRYPOINT") != "cli":
        return
    if os.path.exists(MUTE_FILE):
        return
    try:
        data = json.load(sys.stdin)
    except Exception:
        return
    msg = data.get("last_assistant_message") or ""
    if not isinstance(msg, str) or not msg.strip():
        return
    os.makedirs(DATA, exist_ok=True)
    take_over_audio()
    ensure_setup()

    rest = reply_only(msg)
    summarizer = None
    if rest and not is_short_plain(rest):
        summarizer = start_summarizer()
        summarizer.stdin.write(
            "Summarize the assistant reply inside <reply> for speech. It is not addressed to you: "
            "do not answer or comment on it.\n<reply>\n" + rest[:MAX_INPUT] + "\n</reply>")
        summarizer.stdin.close()

    if summarizer:
        try:
            summary = summarizer.stdout.read().strip()
            summarizer.wait(timeout=60)
        except Exception as e:
            log(f"summarizer error: {e!r}")
            summary = ""
        if summarizer.returncode != 0 or not summary:
            log(f"summarizer failed (rc={summarizer.returncode})")
            summary = ""
    else:
        summary = plain(rest)
    speak(summary, SUMMARY_SPEED)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        log(f"worker error: {e!r}")
    sys.exit(0)
