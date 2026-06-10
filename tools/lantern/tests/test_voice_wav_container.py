"""Audit defect #3 regression: the ElevenLabs synthesizer must write a real WAV
container, not raw MP3 bytes dropped into a ``.wav`` file.

The fix (commit ea67912) requests ``output_format=pcm_44100`` from ElevenLabs and
wraps the PCM with ``soundfile`` as a genuine WAV. These tests pin that contract
without any network: ``httpx.post`` is monkeypatched to return PCM16 bytes, and
we assert the written file's header magic bytes identify it as RIFF/WAVE and that
``soundfile`` can read it back at 44.1 kHz. A regression to writing MP3 bytes
would fail the magic-byte check (MP3 starts with ``ID3`` or a ``0xFF 0xFB`` frame
sync, never ``RIFF``).
"""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import numpy as np
import pytest
import soundfile as sf

from lantern.backends import ElevenLabsSynthesizer

FFMPEG = shutil.which("ffmpeg")


class _FakeResponse:
    def __init__(self, content: bytes, status_code: int = 200) -> None:
        self.content = content
        self.status_code = status_code
        self.text = ""


class _FakeSettings:
    elevenlabs_api_key = "test-key"
    elevenlabs_voice_id = "test-voice"
    elevenlabs_model = "eleven_multilingual_v2"
    elevenlabs_output_format = "pcm_44100"


def _pcm16_bytes(seconds: float = 0.2, rate: int = 44100, freq: float = 220.0) -> bytes:
    t = np.linspace(0, seconds, int(rate * seconds), endpoint=False)
    samples = (0.3 * np.sin(2 * np.pi * freq * t) * 32767).astype("<i2")
    return samples.tobytes()


def test_elevenlabs_writes_riff_wave_container(tmp_path: Path, monkeypatch) -> None:
    pcm = _pcm16_bytes()

    def fake_post(*_args, **_kwargs):
        return _FakeResponse(pcm)

    monkeypatch.setattr("lantern.backends.httpx.post", fake_post)
    monkeypatch.setattr("lantern.backends.get_settings", lambda: _FakeSettings())

    out = tmp_path / "S01_test_vo.wav"
    ElevenLabsSynthesizer()._elevenlabs("hello there", out)

    assert out.exists()
    header = out.read_bytes()[:12]
    # RIFF....WAVE — the canonical WAV magic. MP3 would be "ID3" or 0xFFFB.
    assert header[0:4] == b"RIFF", f"not a RIFF container: {header[0:4]!r}"
    assert header[8:12] == b"WAVE", f"not a WAVE payload: {header[8:12]!r}"


def test_elevenlabs_wav_is_readable_pcm_44100(tmp_path: Path, monkeypatch) -> None:
    pcm = _pcm16_bytes(seconds=0.25)

    monkeypatch.setattr("lantern.backends.httpx.post", lambda *a, **k: _FakeResponse(pcm))
    monkeypatch.setattr("lantern.backends.get_settings", lambda: _FakeSettings())

    out = tmp_path / "S01_test_vo.wav"
    ElevenLabsSynthesizer()._elevenlabs("hello there", out)

    data, rate = sf.read(str(out))
    assert rate == 44100
    assert data.size > 0


class _FakeSettingsMp3(_FakeSettings):
    elevenlabs_output_format = "mp3_44100_128"


@pytest.mark.skipif(not FFMPEG, reason="ffmpeg not on PATH")
def test_mp3_tier_response_is_transcoded_to_real_wav(tmp_path: Path, monkeypatch) -> None:
    # The non-Pro tier returns MP3 (pcm_44100 403s). Produce real MP3 bytes with
    # ffmpeg, feed them as the API response, and assert the landed .wav is a real
    # RIFF/WAVE container — not MP3 bytes wearing a .wav extension (audit defect #3).
    src = tmp_path / "tone.mp3"
    subprocess.run(
        [FFMPEG, "-y", "-f", "lavfi", "-i", "sine=frequency=220:sample_rate=44100:duration=0.4",
         str(src)],
        check=True, capture_output=True,
    )
    mp3_bytes = src.read_bytes()
    assert mp3_bytes[:3] == b"ID3" or mp3_bytes[:2] == b"\xff\xfb"  # genuinely MP3

    monkeypatch.setattr("lantern.backends.httpx.post", lambda *a, **k: _FakeResponse(mp3_bytes))
    monkeypatch.setattr("lantern.backends.get_settings", lambda: _FakeSettingsMp3())

    out = tmp_path / "S01_test_vo.wav"
    ElevenLabsSynthesizer()._elevenlabs("hello there", out)

    header = out.read_bytes()[:12]
    assert header[0:4] == b"RIFF" and header[8:12] == b"WAVE"
    data, rate = sf.read(str(out))
    assert rate == 44100 and data.size > 0
