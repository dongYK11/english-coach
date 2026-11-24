"""Kokoro synthesis, run with the plugin's venv python by voice.py.

stdin: {"text", "speed", "voice", "out", "data"} as JSON → writes a WAV file to "out".
"""
import json
import os
import sys

import soundfile as sf
from kokoro_onnx import Kokoro

req = json.load(sys.stdin)
kokoro = Kokoro(os.path.join(req["data"], "kokoro.onnx"), os.path.join(req["data"], "voices.bin"))
samples, rate = kokoro.create(req["text"], voice=req["voice"], speed=req["speed"], lang="en-us")
sf.write(req["out"], samples, rate)
