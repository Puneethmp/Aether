from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import httpx
import numpy as np
import soundfile as sf

from lantern.config import get_settings
from lantern.utils import run_command


class VoiceGenerationError(RuntimeError):
    pass


def read_vo_text(video_dir: Path) -> str:
    script_path = video_dir / "script.md"
    vo_path = video_dir / "vo.txt"
    if vo_path.exists():
        return vo_path.read_text(encoding="utf-8").strip()
    if script_path.exists():
        return script_path.read_text(encoding="utf-8").strip()
    raise VoiceGenerationError("No script.md or vo.txt found in the provided directory.")


def _write_silence(duration_s: float, path: Path) -> None:
    sample_rate = 44100
    samples = int(duration_s * sample_rate)
    data = np.zeros(samples, dtype="float32")
    path.parent.mkdir(parents=True, exist_ok=True)
    sf.write(str(path), data, sample_rate, format="WAV")


def _parse_loudness_json(stderr: str) -> dict[str, Any]:
    match = re.search(r"(\{.*\})", stderr, flags=re.S)
    if not match:
        raise VoiceGenerationError("Could not parse ffmpeg loudness output.")
    return json.loads(match.group(1))


def measure_loudness(path: Path) -> dict[str, float]:
    command = [
        "ffmpeg",
        "-hide_banner",
        "-nostats",
        "-i",
        str(path),
        "-af",
        "loudnorm=I=-14:TP=-1:LRA=7:print_format=json",
        "-f",
        "null",
        "-",
    ]
    code, _, stderr = run_command(command)
    if code != 0:
        raise VoiceGenerationError("ffmpeg loudness measurement failed.")
    loudness = _parse_loudness_json(stderr)
    return {
        "input_i": float(loudness.get("input_i", 0.0)),
        "input_tp": float(loudness.get("input_tp", 0.0)),
        "input_lra": float(loudness.get("input_lra", 0.0)),
        "input_thresh": float(loudness.get("input_thresh", 0.0)),
    }


def normalize_audio(input_path: Path, output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    command = [
        "ffmpeg",
        "-hide_banner",
        "-nostats",
        "-y",
        "-i",
        str(input_path),
        "-af",
        "loudnorm=I=-14:TP=-1:LRA=7",
        "-ar",
        "44100",
        "-ac",
        "2",
        str(output_path),
    ]
    code, _, _ = run_command(command)
    if code != 0 or not output_path.exists():
        raise VoiceGenerationError("Audio normalization failed via ffmpeg.")


def check_audio_acceptance(path: Path) -> None:
    data, _ = sf.read(str(path))
    if data.ndim > 1:
        data = data.mean(axis=1)
    peak = float(np.max(np.abs(data))) if data.size else 0.0
    if peak >= 0.999:
        raise VoiceGenerationError("Audio clipping detected after normalization.")
    loudness = measure_loudness(path)
    if abs(loudness["input_i"] + 14.0) > 0.5:
        raise VoiceGenerationError(
            f"Loudness off target: {loudness['input_i']} LUFS (expected -14 ±0.5)."
        )
    if loudness["input_tp"] > -1.0:
        raise VoiceGenerationError(
            f"True peak too high: {loudness['input_tp']} dBTP (expected <= -1)."
        )


def _elevenlabs_tts(text: str, output_path: Path) -> None:
    settings = get_settings()
    api_key = settings.elevenlabs_api_key
    voice_id = settings.elevenlabs_voice_id
    if not api_key or not voice_id:
        raise VoiceGenerationError("ElevenLabs API key or voice ID is missing.")
    payload = {
        "text": text,
        "model_id": "eleven_multilingual_v2",
        "voice_settings": {
            "stability": 0.45,
            "similarity_boost": 0.8,
            "style": 0.15,
        },
    }
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"
    headers = {
        "xi-api-key": api_key,
        "Content-Type": "application/json",
    }
    response = httpx.post(url, json=payload, headers=headers, timeout=120)
    if response.status_code != 200:
        raise VoiceGenerationError(
            f"ElevenLabs request failed: {response.status_code} {response.text}"
        )
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_bytes(response.content)


def _kokoro_tts(text: str, output_path: Path) -> None:
    try:
        import kokoro
    except ImportError as exc:
        raise VoiceGenerationError(
            "Kokoro fallback unavailable; install kokoro to generate fallback audio."
        ) from exc
    if not hasattr(kokoro, "generate"):
        raise VoiceGenerationError(
            "Kokoro package does not expose a supported generate() API."
        )
    output_path.parent.mkdir(parents=True, exist_ok=True)
    audio_bytes = kokoro.generate(text, voice="af_heart")
    output_path.write_bytes(audio_bytes)


def generate_voice(video_dir: Path, dry_run: bool = False) -> tuple[Path, Path]:
    text = read_vo_text(video_dir)
    voice_dir = video_dir / "voice"
    voice_dir.mkdir(parents=True, exist_ok=True)
    raw_path = voice_dir / f"{video_dir.name}_vo.wav"
    normalized_path = voice_dir / f"{video_dir.name}_vo_norm.wav"

    if dry_run:
        _write_silence(1.5, raw_path)
        _write_silence(1.5, normalized_path)
        return raw_path, normalized_path

    try:
        _elevenlabs_tts(text, raw_path)
    except VoiceGenerationError:
        try:
            _kokoro_tts(text, raw_path)
        except VoiceGenerationError as fallback_error:
            raise VoiceGenerationError(
                "Voice generation failed for both ElevenLabs and Kokoro."
            ) from fallback_error

    normalize_audio(raw_path, normalized_path)
    check_audio_acceptance(normalized_path)
    return raw_path, normalized_path
