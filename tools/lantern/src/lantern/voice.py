from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING

import numpy as np
import soundfile as sf

from lantern.logger import get_logger, log_event

if TYPE_CHECKING:  # injected backends — type-only, no runtime import (avoids a cycle)
    from lantern.backends import MediaTool, Synthesizer

logger = get_logger("voice")

# Acceptance targets (PRODUCTION_RUNBOOK Phase 2 / CLAUDE.md §17).
TARGET_LUFS = -14.0
LUFS_TOLERANCE = 0.5
MAX_TRUE_PEAK_DBTP = -1.0
CLIPPING_PEAK = 0.999
SILENCE_PEAK = 1e-4


class VoiceGenerationError(RuntimeError):
    pass


@dataclass(frozen=True)
class LoudnessStats:
    """The four integrated-loudness fields ffmpeg ``loudnorm`` prints as JSON."""

    input_i: float
    input_tp: float
    input_lra: float
    input_thresh: float


def read_vo_text(video_dir: Path) -> str:
    script_path = video_dir / "script.md"
    vo_path = video_dir / "vo.txt"
    if vo_path.exists():
        return vo_path.read_text(encoding="utf-8").strip()
    if script_path.exists():
        return script_path.read_text(encoding="utf-8").strip()
    raise VoiceGenerationError("No script.md or vo.txt found in the provided directory.")


def parse_loudnorm_json(stderr: str) -> LoudnessStats:
    """Extract the ``loudnorm`` JSON block from ffmpeg stderr → LoudnessStats.

    Pure and deterministic — no ffmpeg, no I/O — so it is unit-tested against a
    fixed fake stderr blob.
    """
    match = re.search(r"(\{.*\})", stderr, flags=re.S)
    if not match:
        raise VoiceGenerationError("Could not parse ffmpeg loudnorm output.")
    try:
        raw = json.loads(match.group(1))
    except json.JSONDecodeError as exc:
        raise VoiceGenerationError(f"Malformed loudnorm JSON: {exc}") from exc

    def _coerce(key: str) -> float:
        value = raw.get(key)
        if value is None:
            raise VoiceGenerationError(f"loudnorm JSON missing '{key}'.")
        try:
            return float(value)
        except (TypeError, ValueError) as exc:
            raise VoiceGenerationError(f"loudnorm '{key}' is not numeric: {value!r}.") from exc

    return LoudnessStats(
        input_i=_coerce("input_i"),
        input_tp=_coerce("input_tp"),
        input_lra=_coerce("input_lra"),
        input_thresh=_coerce("input_thresh"),
    )


def assert_loudness_on_target(stats: LoudnessStats) -> None:
    """Raise if integrated loudness / true peak are outside the master targets.

    Pure threshold compare — unit-tested with crafted LoudnessStats.
    """
    if abs(stats.input_i - TARGET_LUFS) > LUFS_TOLERANCE:
        raise VoiceGenerationError(
            f"Loudness off target: {stats.input_i} LUFS (expected {TARGET_LUFS} ±{LUFS_TOLERANCE})."
        )
    if stats.input_tp > MAX_TRUE_PEAK_DBTP:
        raise VoiceGenerationError(
            f"True peak too high: {stats.input_tp} dBTP (expected <= {MAX_TRUE_PEAK_DBTP})."
        )


def check_audio_acceptance(path: Path, media: MediaTool) -> None:
    """Run the Phase-2 acceptance gate on a normalized take.

    Silence and clipping are decided from the samples directly (soundfile, no
    ffmpeg); loudness/true-peak come from ``media.measure_loudness``. Every
    branch executes for real — a passing take only passes by clearing all three.
    """
    data, _ = sf.read(str(path))
    if data.ndim > 1:
        data = data.mean(axis=1)
    peak = float(np.max(np.abs(data))) if data.size else 0.0
    if peak < SILENCE_PEAK:
        raise VoiceGenerationError(
            "Silent audio: peak below the noise floor; regenerate the narration."
        )
    if peak >= CLIPPING_PEAK:
        raise VoiceGenerationError("Audio clipping detected after normalization.")
    assert_loudness_on_target(media.measure_loudness(path))


def generate_voice(video_dir: Path, media: MediaTool, synth: Synthesizer) -> tuple[Path, Path]:
    """Synthesize narration, normalize to −14 LUFS, and run the acceptance gate.

    The TTS engine and ffmpeg are injected, so ``--dry-run`` swaps in mocks and
    the normalize + acceptance path still runs end to end.
    """
    text = read_vo_text(video_dir)
    voice_dir = video_dir / "voice"
    voice_dir.mkdir(parents=True, exist_ok=True)
    raw_path = voice_dir / f"{video_dir.name}_vo.wav"
    normalized_path = voice_dir / f"{video_dir.name}_vo_norm.wav"

    log_event(logger, "voice.start", asset_id=video_dir.name, chars=len(text))
    synth.synthesize(text, raw_path)
    media.normalize_audio(raw_path, normalized_path, target_i=int(TARGET_LUFS))
    check_audio_acceptance(normalized_path, media)
    log_event(logger, "voice.done", asset_id=video_dir.name, output=normalized_path.name)
    return raw_path, normalized_path
