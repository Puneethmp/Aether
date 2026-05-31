"""Deterministic loudness tests: the JSON parse and the threshold compare run as
pure functions against fake ffmpeg output (no ffmpeg, no I/O), and the silence /
clipping reject paths run against real tiny WAVs."""

from pathlib import Path

import numpy as np
import pytest
import soundfile as sf

from lantern.backends import MockMediaTool
from lantern.voice import (
    LoudnessStats,
    VoiceGenerationError,
    assert_loudness_on_target,
    check_audio_acceptance,
    parse_loudnorm_json,
)

FAKE_LOUDNORM_STDERR = """
[Parsed_loudnorm_0 @ 0000]
{
    "input_i" : "-14.20",
    "input_tp" : "-1.50",
    "input_lra" : "7.10",
    "input_thresh" : "-24.30",
    "output_i" : "-14.00"
}
size=N/A time=00:00:02 bitrate=N/A
"""


def test_parse_loudnorm_json_extracts_fields() -> None:
    stats = parse_loudnorm_json(FAKE_LOUDNORM_STDERR)
    assert stats == LoudnessStats(
        input_i=-14.20, input_tp=-1.50, input_lra=7.10, input_thresh=-24.30
    )


def test_parse_loudnorm_json_rejects_garbage() -> None:
    with pytest.raises(VoiceGenerationError):
        parse_loudnorm_json("no json block in this output")


def test_parse_loudnorm_json_rejects_missing_field() -> None:
    with pytest.raises(VoiceGenerationError):
        parse_loudnorm_json('{"input_i": "-14.0"}')


def test_assert_loudness_accepts_in_band() -> None:
    assert_loudness_on_target(LoudnessStats(-14.2, -1.5, 7.0, -24.0))  # within ±0.5, TP ok


def test_assert_loudness_rejects_off_target_lufs() -> None:
    with pytest.raises(VoiceGenerationError):
        assert_loudness_on_target(LoudnessStats(-9.0, -1.5, 7.0, -24.0))


def test_assert_loudness_rejects_high_true_peak() -> None:
    with pytest.raises(VoiceGenerationError):
        assert_loudness_on_target(LoudnessStats(-14.0, -0.2, 7.0, -24.0))


def test_check_audio_acceptance_rejects_silence(tmp_path: Path) -> None:
    path = tmp_path / "silent.wav"
    sf.write(str(path), np.zeros(int(44100 * 0.5), dtype="float32"), 44100, format="WAV")
    # A silent take is rejected by the sample-level guard before any ffmpeg call.
    with pytest.raises(VoiceGenerationError):
        check_audio_acceptance(path, MockMediaTool())


def test_check_audio_acceptance_rejects_clipping(tmp_path: Path) -> None:
    path = tmp_path / "clipped.wav"
    sf.write(str(path), np.ones(int(44100 * 0.5), dtype="float32"), 44100, format="WAV")
    with pytest.raises(VoiceGenerationError):
        check_audio_acceptance(path, MockMediaTool())
