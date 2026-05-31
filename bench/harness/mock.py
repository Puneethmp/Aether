"""Mock backends for --dry-run: real (tiny) artifacts, zero GPU/models.

These produce actual .mp4 and .wav files so the quality proxies, cost math,
runner checkpointing, report, and decision logic all execute for real — letting
you (and CI) prove the harness works before spending a cent on a GPU.
"""

from __future__ import annotations

import math
import time
import wave
from pathlib import Path
from typing import Any

import numpy as np


class MockComfyUI:
    """Writes a small synthetic video. Deterministic by seed.

    ~10% of seeds produce a 'static' clip (frozen frames) to exercise the
    LTX-I2V-style failure detection in the quality proxies.
    """

    def __init__(self, fail_every: int = 13, static_every: int = 9, gen_s: float = 0.4) -> None:
        self.fail_every = fail_every
        self.static_every = static_every
        self.gen_s = gen_s
        self._n = 0

    def health(self) -> bool:
        return True

    def generate(self, workflow: dict[str, Any], out_path: Path) -> Path:
        self._n += 1
        time.sleep(self.gen_s)
        if self.fail_every and self._n % self.fail_every == 0:
            raise RuntimeError("mock: simulated ComfyUI OOM")
        seed = _extract_seed(workflow)
        static = self.static_every and (seed % self.static_every == 0)
        _write_mp4(out_path, width=1080, height=1920, fps=24, seconds=2.0, static=static)
        return out_path

    def restart(self) -> float:
        time.sleep(0.2)
        return 0.2


class MockTTS:
    """Writes a sine-wave WAV sized to the script length (~realistic RTF)."""

    def __init__(self, rtf: float = 0.05, sample_rate: int = 24000) -> None:
        self.rtf = rtf
        self.sample_rate = sample_rate

    def synth(self, text: str, out_path: Path) -> tuple[float, float]:
        words = max(1, len(text.split()))
        audio_s = words / 2.5  # ~150 wpm
        t0 = time.time()
        time.sleep(audio_s * self.rtf)
        _write_sine_wav(out_path, self.sample_rate, audio_s)
        return round(time.time() - t0, 4), audio_s


def _extract_seed(workflow: dict[str, Any]) -> int:
    import json

    txt = json.dumps(workflow)
    for tok in txt.replace(",", " ").replace(":", " ").split():
        if tok.isdigit() and len(tok) >= 2:
            return int(tok)
    return 42


def _write_mp4(path: Path, width: int, height: int, fps: int, seconds: float, static: bool) -> None:
    import cv2  # local import so non-video dry-runs don't need it

    path.parent.mkdir(parents=True, exist_ok=True)
    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    vw = cv2.VideoWriter(str(path), fourcc, fps, (width, height))
    frames = int(fps * seconds)
    base = np.random.RandomState(0).randint(20, 230, (height, width, 3), dtype=np.uint8)
    for i in range(frames):
        if static:
            frame = base
        else:
            shift = (i * 7) % 255
            frame = (base.astype(int) + shift) % 255
            frame = frame.astype(np.uint8)
        vw.write(frame)
    vw.release()


def _write_sine_wav(path: Path, sr: int, seconds: float) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    n = int(sr * seconds)
    t = np.arange(n) / sr
    wave_data = (0.3 * np.sin(2 * math.pi * 220 * t) * 32767).astype(np.int16)
    with wave.open(str(path), "w") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(wave_data.tobytes())
