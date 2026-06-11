"""Injectable backends for the four external systems lantern talks to:
ElevenLabs (TTS), ffmpeg/ffprobe (media), WhisperX (transcription), and the
YouTube Analytics/Data APIs.

Each system is a thin ``Protocol`` with a real implementation (network / GPU /
binaries) and a mock implementation that writes *real* tiny artifacts by reusing
``bench/harness/mock.py``. ``Backends.real()`` wires the live ones;
``Backends.mock()`` wires the mocks so ``--dry-run`` runs the whole CLI with
zero keys/GPU/ffmpeg while the genuine reject paths (LUFS / clipping / ffprobe /
gate) still execute against the fixtures.
"""

from __future__ import annotations

import shutil
import sys
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Any, Protocol

import httpx
import numpy as np
import soundfile as sf

from lantern import _bench  # noqa: F401  side effect: puts bench/ on sys.path
from lantern.config import get_settings
from lantern.logger import get_logger, log_event
from lantern.models import WordTiming
from lantern.utils import run_command
from lantern.voice import LoudnessStats, VoiceGenerationError, parse_loudnorm_json

from harness.mock import _write_mp4, _write_sine_wav  # noqa: E402  (needs bench on path)

logger = get_logger("backends")

TARGET_W, TARGET_H = 1080, 1920
_SCALE_PAD = (
    "scale=1080:1920:force_original_aspect_ratio=decrease,"
    "pad=1080:1920:(ow-iw)/2:(oh-ih)/2,setsar=1"
)


def _escape_subtitles_path(path: Path) -> str:
    """Make a path safe inside ffmpeg's ``subtitles=`` filter argument.

    The filter parses ``:`` as an option separator, so a Windows drive colon
    (``C:/...``) breaks it. Use forward slashes, escape the colon, and single-
    quote the value. No-op on POSIX paths (no colon), so it stays portable to the
    Linux production host.
    """
    posix = path.as_posix().replace(":", r"\:")
    return f"'{posix}'"


class MediaError(RuntimeError):
    pass


class TranscriptionError(RuntimeError):
    pass


class AnalyticsError(RuntimeError):
    pass


# --------------------------------------------------------------------------- #
# Protocols
# --------------------------------------------------------------------------- #
class Synthesizer(Protocol):
    def synthesize(self, text: str, out_path: Path) -> None: ...


class MediaTool(Protocol):
    def measure_loudness(self, path: Path) -> LoudnessStats: ...
    def normalize_audio(self, src: Path, dst: Path, target_i: int = -14) -> None: ...
    def transcode(self, src: Path, dst: Path) -> None: ...
    def trim_concat(self, segments: list[tuple[Path, float | None]], out_path: Path) -> None: ...
    def prepend_or_append(
        self, asset: Path, main: Path, out_path: Path, *, prepend: bool
    ) -> None: ...
    def render_final(
        self,
        *,
        visual: Path,
        voice: Path,
        music: Path,
        captions: Path,
        out_path: Path,
        target_i: int,
    ) -> None: ...
    def probe_resolution(self, path: Path) -> tuple[int, int]: ...


class Transcriber(Protocol):
    def transcribe(self, audio_path: Path, work_dir: Path) -> list[WordTiming]: ...


class AnalyticsApi(Protocol):
    def aggregate(self, video_id: str, *, is_short: bool) -> dict[str, Any]: ...
    def retention(self, video_id: str, *, is_short: bool) -> dict[str, Any]: ...
    def publish_date(self, video_id: str) -> date | None: ...


# --------------------------------------------------------------------------- #
# Real implementations
# --------------------------------------------------------------------------- #
class ElevenLabsSynthesizer:
    """ElevenLabs hero voice, Kokoro ``af_heart`` as a draft-only fallback.

    Always lands a *real WAV* at ``out_path`` regardless of which container the
    account's tier allows. ``pcm_*`` responses are wrapped directly; compressed
    responses (``mp3_*`` — the all-tier default, since ``pcm_44100`` is Pro-only
    and 403s on free/Starter) are written with their true extension and then
    transcoded to WAV via ffmpeg, so the downstream LUFS/acceptance step never
    sees MP3 bytes inside a ``.wav`` (the original P2 bug). Speaker Boost on,
    model + voice settings per PRODUCTION_RUNBOOK Phase 2.
    """

    def synthesize(self, text: str, out_path: Path) -> None:
        try:
            self._elevenlabs(text, out_path)
        except VoiceGenerationError:
            log_event(logger, "voice.elevenlabs_failed_fallback_kokoro", level=30)
            self._kokoro(text, out_path)

    def _elevenlabs(self, text: str, out_path: Path) -> None:
        settings = get_settings()
        api_key = settings.elevenlabs_api_key
        voice_id = settings.elevenlabs_voice_id
        if not api_key or not voice_id:
            raise VoiceGenerationError("ElevenLabs API key or voice ID is missing.")
        output_format = settings.elevenlabs_output_format
        payload = {
            "text": text,
            "model_id": settings.elevenlabs_model,
            "voice_settings": {
                "stability": 0.45,
                "similarity_boost": 0.8,
                "style": 0.15,
                "use_speaker_boost": True,
            },
        }
        url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"
        response = httpx.post(
            url,
            params={"output_format": output_format},
            json=payload,
            headers={"xi-api-key": api_key, "Content-Type": "application/json"},
            timeout=120,
        )
        if response.status_code != 200:
            raise VoiceGenerationError(
                f"ElevenLabs request failed: {response.status_code} {response.text}"
            )
        out_path.parent.mkdir(parents=True, exist_ok=True)
        self._write_wav(response.content, output_format, out_path)

    @staticmethod
    def _write_wav(audio: bytes, output_format: str, out_path: Path) -> None:
        """Land ``audio`` as a genuine WAV at ``out_path`` based on its container.

        ``pcm_<rate>`` is raw little-endian int16 → wrapped with soundfile. Any
        other (compressed) format is decoded by ffmpeg from a temp file carrying
        the real extension, which also future-proofs the LUFS step against silent
        container/extension mismatches.
        """
        if output_format.startswith("pcm_"):
            try:
                rate = int(output_format.split("_")[1])
            except (IndexError, ValueError) as exc:
                raise VoiceGenerationError(f"Bad pcm output_format: {output_format!r}.") from exc
            pcm = np.frombuffer(audio, dtype="<i2")
            sf.write(str(out_path), pcm, rate, subtype="PCM_16", format="WAV")
            return
        ext = output_format.split("_", 1)[0] or "mp3"  # mp3_44100_128 -> mp3
        tmp = out_path.with_suffix(f".{ext}")
        tmp.write_bytes(audio)
        code, _, stderr = run_command(
            ["ffmpeg", "-hide_banner", "-nostats", "-y", "-i", str(tmp),
             "-ar", "44100", "-ac", "1", str(out_path)]
        )
        tmp.unlink(missing_ok=True)
        if code != 0 or not out_path.exists():
            raise VoiceGenerationError(
                f"Failed to transcode ElevenLabs {ext} audio to WAV. {stderr}"
            )

    def _kokoro(self, text: str, out_path: Path) -> None:
        try:
            import kokoro
        except ImportError as exc:
            raise VoiceGenerationError(
                "Voice generation failed for both ElevenLabs and Kokoro."
            ) from exc
        if not hasattr(kokoro, "generate"):
            raise VoiceGenerationError("Kokoro does not expose a supported generate() API.")
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_bytes(kokoro.generate(text, voice="af_heart"))


class FFmpegMediaTool:
    """All ffmpeg/ffprobe operations behind one injectable surface."""

    def measure_loudness(self, path: Path) -> LoudnessStats:
        code, _, stderr = run_command(
            [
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
        )
        if code != 0:
            raise MediaError("ffmpeg loudness measurement failed.")
        return parse_loudnorm_json(stderr)

    def normalize_audio(self, src: Path, dst: Path, target_i: int = -14) -> None:
        # Quiet narration can't reach the target under a -1 dBTP ceiling with one
        # loudnorm pass: real ElevenLabs voice arrives ~-22..-24 LUFS, and
        # single-pass loudnorm lands ~1-2 LU short (a real take measured -15.22).
        # Normalize in two measured stages — gain-to-target + true-peak limiter,
        # then a corrective trim + limiter. Stage 1's limiter shaves a little
        # loudness; stage 2 measures that and trims it back, converging to
        # target ±0.5 while holding true peak under -1 dBTP. Works for loud
        # sources too (stage 1's gain is just negative; the limiter no-ops).
        dst.parent.mkdir(parents=True, exist_ok=True)
        stage1 = dst.with_name(f"{dst.stem}_n1.wav")
        self._gain_and_limit(src, stage1, target_i - self.measure_loudness(src).input_i)
        self._gain_and_limit(stage1, dst, target_i - self.measure_loudness(stage1).input_i)
        stage1.unlink(missing_ok=True)
        if not dst.exists():
            raise MediaError("Audio normalization failed via ffmpeg.")

    def _gain_and_limit(self, src: Path, dst: Path, gain_db: float) -> None:
        # asc=1 smooths the limiter so true peak settles well under -1 dBTP;
        # level=disabled stops alimiter's auto-makeup from fighting our gain.
        code, _, stderr = run_command(
            [
                "ffmpeg",
                "-hide_banner",
                "-nostats",
                "-y",
                "-i",
                str(src),
                "-af",
                f"volume={gain_db:.3f}dB,alimiter=limit=0.891:asc=1:level=disabled",
                "-ar",
                "44100",
                "-ac",
                "2",
                str(dst),
            ]
        )
        if code != 0 or not dst.exists():
            raise MediaError(f"Audio normalization failed via ffmpeg. {stderr}")

    def transcode(self, src: Path, dst: Path) -> None:
        dst.parent.mkdir(parents=True, exist_ok=True)
        code, _, stderr = run_command(
            ["ffmpeg", "-hide_banner", "-nostats", "-y", "-i", str(src), str(dst)]
        )
        if code != 0 or not dst.exists():
            raise MediaError(f"Transcode failed: {src} -> {dst}. {stderr}")

    def trim_concat(self, segments: list[tuple[Path, float | None]], out_path: Path) -> None:
        if not segments:
            raise MediaError("trim_concat requires at least one segment.")
        out_path.parent.mkdir(parents=True, exist_ok=True)
        inputs: list[str] = []
        filters: list[str] = []
        labels: list[str] = []
        for i, (clip, duration) in enumerate(segments):
            inputs += ["-i", str(clip)]
            trim = f"trim=0:{duration:.3f}," if duration is not None else ""
            filters.append(f"[{i}:v]{trim}setpts=PTS-STARTPTS,{_SCALE_PAD}[v{i}]")
            labels.append(f"[v{i}]")
        graph = (
            ";".join(filters) + ";" + "".join(labels) + f"concat=n={len(segments)}:v=1:a=0[outv]"
        )
        code, _, stderr = run_command(
            [
                "ffmpeg",
                "-hide_banner",
                "-nostats",
                "-y",
                *inputs,
                "-filter_complex",
                graph,
                "-map",
                "[outv]",
                "-c:v",
                "libx264",
                "-preset",
                "slow",
                "-crf",
                "18",
                "-pix_fmt",
                "yuv420p",
                "-an",
                str(out_path),
            ]
        )
        if code != 0:
            raise MediaError(f"Failed to trim/concat clips. {stderr}")

    def prepend_or_append(self, asset: Path, main: Path, out_path: Path, *, prepend: bool) -> None:
        if not asset.exists():
            raise MediaError(f"Branding asset not found: {asset}")
        order = (asset, main) if prepend else (main, asset)
        list_file = out_path.parent / "asset_concat.txt"
        list_file.parent.mkdir(parents=True, exist_ok=True)
        list_file.write_text("".join(f"file '{p.as_posix()}'\n" for p in order), encoding="utf-8")
        code, _, stderr = run_command(
            [
                "ffmpeg",
                "-hide_banner",
                "-nostats",
                "-y",
                "-f",
                "concat",
                "-safe",
                "0",
                "-i",
                str(list_file),
                "-c",
                "copy",
                str(out_path),
            ]
        )
        if code != 0:
            raise MediaError(f"Failed to splice branding asset. {stderr}")

    def render_final(
        self,
        *,
        visual: Path,
        voice: Path,
        music: Path,
        captions: Path,
        out_path: Path,
        target_i: int,
    ) -> None:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        # Music ducked to ~−15 dB under the VO spine (runbook: −12..−18 dB band).
        # loudnorm must live INSIDE the complex graph: ffmpeg rejects a simple
        # -af filter on a stream already produced by -filter_complex ([aout]).
        filter_complex = (
            "[2:a]volume=0.17[a_music];"
            "[1:a]volume=1.0[a_voice];"
            "[a_voice][a_music]amix=inputs=2:duration=longest:dropout_transition=0,"
            f"loudnorm=I={target_i}:TP=-1:LRA=7[aout]"
        )
        code, _, stderr = run_command(
            [
                "ffmpeg",
                "-hide_banner",
                "-nostats",
                "-y",
                "-i",
                str(visual),
                "-i",
                str(voice),
                "-i",
                str(music),
                "-filter_complex",
                filter_complex,
                "-map",
                "0:v",
                "-map",
                "[aout]",
                "-vf",
                f"subtitles={_escape_subtitles_path(captions)}",
                "-c:v",
                "libx264",
                "-profile:v",
                "high",
                "-pix_fmt",
                "yuv420p",
                "-c:a",
                "aac",
                "-b:a",
                "192k",
                "-shortest",
                str(out_path),
            ]
        )
        if code != 0:
            raise MediaError(f"Failed to render final edit. {stderr}")

    def probe_resolution(self, path: Path) -> tuple[int, int]:
        import json

        code, stdout, stderr = run_command(
            [
                "ffprobe",
                "-v",
                "error",
                "-select_streams",
                "v:0",
                "-show_entries",
                "stream=width,height",
                "-of",
                "json",
                str(path),
            ]
        )
        if code != 0:
            raise MediaError(f"ffprobe failed for {path}. {stderr}")
        streams = json.loads(stdout).get("streams", [])
        if not streams:
            raise MediaError(f"Could not read a video stream from {path}.")
        return int(streams[0].get("width", 0)), int(streams[0].get("height", 0))


class WhisperXTranscriber:
    """Word-level timings from WhisperX (GPU)."""

    def transcribe(self, audio_path: Path, work_dir: Path) -> list[WordTiming]:
        import json

        work_dir.mkdir(parents=True, exist_ok=True)
        whisperx = shutil.which("whisperx")
        head = [whisperx] if whisperx else [sys.executable, "-m", "whisperx"]
        code, _, stderr = run_command(
            [
                *head,
                str(audio_path),
                "--output_format",
                "json",
                "--language",
                "en",
                "--output_dir",
                str(work_dir),
            ]
        )
        if code != 0:
            raise TranscriptionError(f"WhisperX failed: exit {code}. stderr: {stderr}")
        json_files = list(work_dir.glob("*.json"))
        if not json_files:
            raise TranscriptionError("WhisperX did not produce a JSON timing file.")
        raw = json.loads(json_files[0].read_text(encoding="utf-8"))
        return _word_timings_from_whisperx(raw)


class YouTubeAnalytics:
    """YouTube Analytics (aggregate + retention) and Data API (publish date)."""

    def _creds(self) -> Any:
        from google.auth.transport.requests import Request
        from google.oauth2.credentials import Credentials

        settings = get_settings()
        if not all(
            [
                settings.youtube_client_id,
                settings.youtube_client_secret,
                settings.youtube_refresh_token,
            ]
        ):
            raise AnalyticsError("YouTube OAuth configuration missing from .env.")
        creds = Credentials(
            token=None,
            refresh_token=settings.youtube_refresh_token,
            client_id=settings.youtube_client_id,
            client_secret=settings.youtube_client_secret,
            token_uri=settings.youtube_token_uri,
            scopes=[
                "https://www.googleapis.com/auth/yt-analytics.readonly",
                "https://www.googleapis.com/auth/youtube.readonly",
            ],
        )
        creds.refresh(Request())
        return creds

    def _analytics(self) -> Any:
        from googleapiclient.discovery import build

        return build("youtubeAnalytics", "v2", credentials=self._creds(), cache_discovery=False)

    def aggregate(self, video_id: str, *, is_short: bool) -> dict[str, Any]:
        filters = f"video=={video_id}"
        if is_short:
            filters += ";creatorContentType==shorts"
        result = (
            self._analytics()
            .reports()
            .query(
                ids="channel==MINE",
                startDate="2024-01-01",
                endDate=date.today().isoformat(),
                metrics=",".join(
                    [
                        "views",
                        "engagedViews",
                        "averageViewPercentage",
                        "averageViewDuration",
                        "subscribersGained",
                        "shares",
                    ]
                ),
                filters=filters,
                dimensions="video",
            )
            .execute()
        )
        return dict(result)

    def retention(self, video_id: str, *, is_short: bool) -> dict[str, Any]:
        # Per-moment retention requires dimensions=elapsedVideoTimeRatio and
        # cannot be mixed with the aggregate metrics above (that query 400s).
        filters = f"video=={video_id}"
        if is_short:
            filters += ";creatorContentType==shorts"
        result = (
            self._analytics()
            .reports()
            .query(
                ids="channel==MINE",
                startDate="2024-01-01",
                endDate=date.today().isoformat(),
                metrics="audienceWatchRatio,relativeRetentionPerformance",
                filters=filters,
                dimensions="elapsedVideoTimeRatio",
            )
            .execute()
        )
        return dict(result)

    def publish_date(self, video_id: str) -> date | None:
        from googleapiclient.discovery import build

        service = build("youtube", "v3", credentials=self._creds(), cache_discovery=False)
        items = service.videos().list(part="snippet", id=video_id).execute().get("items", [])
        if not items:
            return None
        published_at = items[0].get("snippet", {}).get("publishedAt")
        if not published_at:
            return None
        return date.fromisoformat(published_at[:10])


# --------------------------------------------------------------------------- #
# Mock implementations (real tiny artifacts; zero keys/GPU/ffmpeg)
# --------------------------------------------------------------------------- #
class MockSynthesizer:
    def synthesize(self, text: str, out_path: Path) -> None:
        seconds = max(0.6, len(text.split()) / 2.5)  # ~150 wpm
        _write_sine_wav(out_path, 44100, seconds)


class MockMediaTool:
    """Returns on-target loudness / 1080×1920 and writes real tiny mp4/wav, so
    the acceptance gate, trim/placement, and ffprobe check all execute for real
    and only *pass* by clearing the genuine thresholds."""

    def measure_loudness(self, path: Path) -> LoudnessStats:
        return LoudnessStats(input_i=-14.0, input_tp=-1.5, input_lra=7.0, input_thresh=-24.0)

    def normalize_audio(self, src: Path, dst: Path, target_i: int = -14) -> None:
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dst)

    def transcode(self, src: Path, dst: Path) -> None:
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dst)

    def trim_concat(self, segments: list[tuple[Path, float | None]], out_path: Path) -> None:
        total = sum(d for _, d in segments if d is not None) or 2.0
        _write_mp4(out_path, TARGET_W, TARGET_H, 24, float(total), static=False)

    def prepend_or_append(self, asset: Path, main: Path, out_path: Path, *, prepend: bool) -> None:
        _write_mp4(out_path, TARGET_W, TARGET_H, 24, 2.5, static=False)

    def render_final(
        self,
        *,
        visual: Path,
        voice: Path,
        music: Path,
        captions: Path,
        out_path: Path,
        target_i: int,
    ) -> None:
        _write_mp4(out_path, TARGET_W, TARGET_H, 24, 2.0, static=False)

    def probe_resolution(self, path: Path) -> tuple[int, int]:
        return TARGET_W, TARGET_H


class MockTranscriber:
    """Simulates WhisperX by timing the known script text (no audio model)."""

    def transcribe(self, audio_path: Path, work_dir: Path) -> list[WordTiming]:
        video_dir = audio_path.parent.parent
        text = ""
        for name in ("vo.txt", "script.md"):
            candidate = video_dir / name
            if candidate.exists():
                text = candidate.read_text(encoding="utf-8")
                break
        tokens = [t for t in text.replace("\n", " ").split() if t] or [video_dir.name]
        out: list[WordTiming] = []
        start = 0.0
        for token in tokens:
            out.append(WordTiming(word=token, start=round(start, 3), end=round(start + 0.35, 3)))
            start += 0.35
        return out


class MockAnalytics:
    def aggregate(self, video_id: str, *, is_short: bool) -> dict[str, Any]:
        # Short AVP 67% → "good" (>=65); long-form 42% → "good" (>=40).
        avp = 67.0 if is_short else 42.0
        return {
            "columnHeaders": [
                {"name": "views"},
                {"name": "engagedViews"},
                {"name": "averageViewPercentage"},
                {"name": "averageViewDuration"},
                {"name": "subscribersGained"},
                {"name": "shares"},
            ],
            "rows": [[1234, 789, avp, 103.7, 7, 4]],
        }

    def retention(self, video_id: str, *, is_short: bool) -> dict[str, Any]:
        return {
            "columnHeaders": [
                {"name": "elapsedVideoTimeRatio"},
                {"name": "audienceWatchRatio"},
                {"name": "relativeRetentionPerformance"},
            ],
            "rows": [
                [0.0, 0.95, 1.20],
                [0.25, 0.78, 1.10],
                [0.50, 0.64, 1.02],
                [0.75, 0.52, 0.95],
            ],
        }

    def publish_date(self, video_id: str) -> date | None:
        return date.today()  # fresh → exercises the "younger than 72h" warning


# --------------------------------------------------------------------------- #
# Container
# --------------------------------------------------------------------------- #
@dataclass
class Backends:
    synthesizer: Synthesizer
    media: MediaTool
    transcriber: Transcriber
    analytics: AnalyticsApi

    @classmethod
    def real(cls) -> Backends:
        return cls(
            synthesizer=ElevenLabsSynthesizer(),
            media=FFmpegMediaTool(),
            transcriber=WhisperXTranscriber(),
            analytics=YouTubeAnalytics(),
        )

    @classmethod
    def mock(cls) -> Backends:
        return cls(
            synthesizer=MockSynthesizer(),
            media=MockMediaTool(),
            transcriber=MockTranscriber(),
            analytics=MockAnalytics(),
        )


def _word_timings_from_whisperx(raw: dict[str, Any]) -> list[WordTiming]:
    """Flatten WhisperX JSON (segment list with per-word timings, or a flat word
    list) into WordTiming. Tolerant of the ``word``/``text`` key variants."""
    words: list[WordTiming] = []
    if isinstance(raw.get("segments"), list):
        for segment in raw["segments"]:
            for word in segment.get("words", []):
                parsed = _coerce_word(word)
                if parsed is not None:
                    words.append(parsed)
    if not words and isinstance(raw.get("words"), list):
        for word in raw["words"]:
            parsed = _coerce_word(word)
            if parsed is not None:
                words.append(parsed)
    return words


def _coerce_word(word: dict[str, Any]) -> WordTiming | None:
    token = word.get("word", word.get("text"))
    start = word.get("start")
    end = word.get("end")
    if token is None or start is None or end is None:
        return None  # WhisperX omits timings for some tokens; skip them
    return WordTiming(word=str(token).strip(), start=float(start), end=float(end))
