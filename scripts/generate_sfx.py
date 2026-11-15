"""Generate crisp procedural WAV micro-SFX locally without external assets."""

from __future__ import annotations

import math
from pathlib import Path
import random
import struct
import wave

SAMPLE_RATE = 44100


def _write_mono_wav(path: Path, samples: list[float]) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        frames = bytearray()
        for sample in samples:
            clamped = max(-1.0, min(1.0, sample))
            frames.extend(struct.pack("<h", int(clamped * 32767)))
        wf.writeframes(bytes(frames))
    return path


def _make_whoosh(duration_s: float = 0.22) -> list[float]:
    rng = random.Random(42)
    total = int(SAMPLE_RATE * duration_s)
    samples: list[float] = []
    lp = 0.0
    for i in range(total):
        t = i / total
        env = math.sin(math.pi * t) ** 1.6
        alpha = 0.04 + 0.22 * math.sin(math.pi * t)
        noise = rng.uniform(-1.0, 1.0)
        lp = lp + alpha * (noise - lp)
        samples.append(lp * env * 0.45)
    return samples


def _make_pop(duration_s: float = 0.09) -> list[float]:
    total = int(SAMPLE_RATE * duration_s)
    samples: list[float] = []
    phase = 0.0
    for i in range(total):
        t = i / total
        freq = 540.0 * math.exp(-3.4 * t) + 140.0
        phase += 2.0 * math.pi * freq / SAMPLE_RATE
        env = math.exp(-9.0 * t) * min(1.0, i / (0.004 * SAMPLE_RATE))
        samples.append(math.sin(phase) * env * 0.35)
    return samples


def _make_scribble(duration_s: float = 0.19) -> list[float]:
    rng = random.Random(99)
    total = int(SAMPLE_RATE * duration_s)
    samples: list[float] = []
    prev = 0.0
    for i in range(total):
        t = i / total
        stroke_mod = 0.5 + 0.5 * math.sin(2.0 * math.pi * 16.0 * t)
        env = math.sin(math.pi * t) * stroke_mod
        noise = rng.uniform(-1.0, 1.0)
        hp = noise - prev * 0.85
        prev = noise
        samples.append(hp * env * 0.18)
    return samples


def generate_all_sfx(output_dir: Path) -> dict[str, Path]:
    """Generate whoosh.wav, pop.wav, and scribble.wav into output_dir."""
    return {
        "whoosh": _write_mono_wav(output_dir / "whoosh.wav", _make_whoosh()),
        "pop": _write_mono_wav(output_dir / "pop.wav", _make_pop()),
        "scribble": _write_mono_wav(output_dir / "scribble.wav", _make_scribble()),
    }


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    out = root / "public" / "sfx"
    created = generate_all_sfx(out)
    for name, path in created.items():
        print(f"Generated {name}: {path}")
