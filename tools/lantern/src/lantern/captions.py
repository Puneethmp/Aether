from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

from lantern.models import CaptionSegment, WordTiming
from lantern.utils import run_command


class CaptionGenerationError(RuntimeError):
    pass


def _group_word_timings(words: list[WordTiming]) -> list[CaptionSegment]:
    if not words:
        return []
    segments: list[CaptionSegment] = []
    current_words = [words[0]]
    for word in words[1:]:
        last = current_words[-1]
        if len(current_words) >= 3 or word.start - last.end > 0.45:
            segments.append(
                CaptionSegment(
                    start=current_words[0].start,
                    end=current_words[-1].end,
                    text=" ".join(w.word for w in current_words),
                )
            )
            current_words = [word]
        else:
            current_words.append(word)
    segments.append(
        CaptionSegment(
            start=current_words[0].start,
            end=current_words[-1].end,
            text=" ".join(w.word for w in current_words),
        )
    )
    return segments


def _format_ass_time(seconds: float) -> str:
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = seconds % 60
    centis = int((secs - int(secs)) * 100)
    return f"{hours:d}:{minutes:02d}:{int(secs):02d}.{centis:02d}"


def _format_srt_time(seconds: float) -> str:
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    millis = int((seconds - int(seconds)) * 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"


def _render_ass(segments: list[CaptionSegment]) -> str:
    header = [
        "[Script Info]",
        "ScriptType: v4.00+",
        "PlayResX: 1080",
        "PlayResY: 1920",
        "ScaledBorderAndShadow: yes",
        "[/Script Info]",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
        "Style: Default,Arial,54,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,2,2,2,50,50,80,1",
        "[Events]",
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
    ]
    lines: list[str] = []
    for segment in segments:
        words = segment.text.split()
        if len(words) > 1:
            normal = " ".join(words[:-1])
            highlighted = words[-1]
            text = f"{normal} {{\\c&H4BB0E8&}}{highlighted}" if normal else f"{{\\c&H4BB0E8&}}{highlighted}"
        else:
            text = f"{{\\c&H4BB0E8&}}{segment.text}"
        lines.append(
            f"Dialogue: 0,{_format_ass_time(segment.start)},{_format_ass_time(segment.end)},Default,,0,0,0,,{text}"
        )
    return "\n".join(header + lines)


def _render_srt(segments: list[CaptionSegment]) -> str:
    lines: list[str] = []
    for index, segment in enumerate(segments, start=1):
        lines.extend(
            [
                str(index),
                f"{_format_srt_time(segment.start)} --> {_format_srt_time(segment.end)}",
                segment.text,
                "",
            ]
        )
    return "\n".join(lines).strip() + "\n"


def _read_word_timings_from_json(path: Path) -> list[WordTiming]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    words = raw.get("words") or raw.get("segments") or []
    return [WordTiming(**word) for word in words]


def run_whisperx(audio_path: Path, output_dir: Path) -> list[WordTiming]:
    output_dir.mkdir(parents=True, exist_ok=True)
    candidate = shutil.which("whisperx")
    if candidate:
        command = [
            candidate,
            str(audio_path),
            "--output_format",
            "json",
            "--language",
            "en",
            "--output_dir",
            str(output_dir),
        ]
    else:
        command = [
            sys.executable,
            "-m",
            "whisperx",
            str(audio_path),
            "--output_format",
            "json",
            "--language",
            "en",
            "--output_dir",
            str(output_dir),
        ]
    code, _, stderr = run_command(command)
    if code != 0:
        raise CaptionGenerationError(
            f"WhisperX failed: exit {code}. stderr: {stderr}"
        )
    json_files = list(output_dir.glob("*.json"))
    if not json_files:
        raise CaptionGenerationError("WhisperX did not produce a JSON timing file.")
    return _read_word_timings_from_json(json_files[0])


def dummy_word_timings(text: str) -> list[WordTiming]:
    tokens = [token for token in text.replace("\n", " ").split() if token]
    out: list[WordTiming] = []
    start = 0.0
    for token in tokens:
        duration = 0.35
        out.append(WordTiming(word=token, start=start, end=start + duration))
        start += duration
    return out


def generate_captions(video_dir: Path, dry_run: bool = False) -> tuple[Path, Path]:
    voice_dir = video_dir / "voice"
    audio_path = next(voice_dir.glob("*_vo_norm.wav"), None)
    if audio_path is None:
        raise CaptionGenerationError("Normalized voice audio not found in voice/.")
    captions_dir = video_dir / "captions"
    captions_dir.mkdir(parents=True, exist_ok=True)
    ass_path = captions_dir / f"{video_dir.name}.ass"
    srt_path = captions_dir / f"{video_dir.name}.srt"
    if dry_run:
        text = (video_dir / "script.md").read_text(encoding="utf-8") if (video_dir / "script.md").exists() else ""
        word_timings = dummy_word_timings(text or video_dir.name)
    else:
        temp_dir = captions_dir / "whisperx"
        word_timings = run_whisperx(audio_path, temp_dir)
    segments = _group_word_timings(word_timings)
    ass_path.write_text(_render_ass(segments), encoding="utf-8")
    srt_path.write_text(_render_srt(segments), encoding="utf-8")
    return ass_path, srt_path
