"""Real-mode regression: normalize_audio must hit the loudness target within the
acceptance window even for QUIET sources.

Surfaced by the first real ElevenLabs run: the voice arrived ~-24 LUFS, and a
single loudnorm pass landed -15.22 LUFS (outside ±0.5) because reaching -14 LUFS
under a -1 dBTP ceiling needs gain the single pass won't apply. The two-stage
gain+limiter+trim normalize converges to target. ffmpeg-gated (skips without it).
"""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import pytest

from lantern.backends import FFmpegMediaTool

FFMPEG = shutil.which("ffmpeg")

TARGET = -14
TOL = 0.5  # matches lantern.voice.LUFS_TOLERANCE


def _quiet_tone(dst: Path, *, atten_db: int) -> None:
    # A deliberately quiet ~-24 LUFS tone (full-scale sine ~-3 LUFS, minus atten).
    subprocess.run(
        [FFMPEG, "-y", "-f", "lavfi",
         "-i", "sine=frequency=200:sample_rate=44100:duration=6",
         "-af", f"volume=-{atten_db}dB", "-ac", "1", str(dst)],
        check=True, capture_output=True,
    )


@pytest.mark.skipif(not FFMPEG, reason="ffmpeg not on PATH")
@pytest.mark.parametrize("atten_db", [21, 12])  # ~-24 LUFS (quiet) and ~-15 LUFS
def test_normalize_hits_target_for_quiet_and_normal_sources(tmp_path: Path, atten_db: int) -> None:
    media = FFmpegMediaTool()
    src = tmp_path / "src.wav"
    dst = tmp_path / "norm.wav"
    _quiet_tone(src, atten_db=atten_db)

    media.normalize_audio(src, dst, target_i=TARGET)

    stats = media.measure_loudness(dst)
    assert abs(stats.input_i - TARGET) <= TOL, f"{stats.input_i} LUFS off target {TARGET}±{TOL}"
    assert stats.input_tp <= -1.0 + 1e-6, f"true peak {stats.input_tp} exceeds -1 dBTP"
    # the stage-1 temp file must be cleaned up
    assert not (dst.with_name(f"{dst.stem}_n1.wav")).exists()
