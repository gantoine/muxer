#!/usr/bin/env python3
"""Generate the app's notification sounds into app/src/main/res/raw.

approval: two rising notes, an agent is blocked until you answer.
completion: one soft chime, an agent finished.
"""
import math
import os
import struct
import wave

RATE = 44100
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "app", "src", "main", "res", "raw")


def note(freq, seconds, decay, volume):
    """A bell-like tone: the fundamental plus a quieter octave, fast attack, exponential decay."""
    samples = []
    attack = int(RATE * 0.005)
    for i in range(int(RATE * seconds)):
        t = i / RATE
        envelope = min(1.0, i / attack) * math.exp(-t * decay)
        value = math.sin(2 * math.pi * freq * t) + 0.3 * math.sin(2 * math.pi * freq * 2 * t)
        samples.append(volume * envelope * value / 1.3)
    return samples


def silence(seconds):
    return [0.0] * int(RATE * seconds)


def write(name, samples):
    fade = int(RATE * 0.01)
    for i in range(fade):
        samples[-1 - i] *= i / fade
    os.makedirs(OUT, exist_ok=True)
    target = os.path.join(OUT, f"{name}.wav")
    with wave.open(target, "wb") as out:
        out.setnchannels(1)
        out.setsampwidth(2)
        out.setframerate(RATE)
        out.writeframes(b"".join(struct.pack("<h", int(max(-1.0, min(1.0, s)) * 32767)) for s in samples))
    print(target)


# E5 then A5: an upward interval reads as a question.
write("approval", note(659.25, 0.16, 9, 0.8) + silence(0.04) + note(880.0, 0.45, 6, 0.8))
# A single C6 that rings out quietly.
write("completion", note(1046.5, 0.7, 5, 0.55))
