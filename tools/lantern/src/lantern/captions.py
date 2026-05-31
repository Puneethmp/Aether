from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from lantern.logger import get_logger, log_event
from lantern.models import WordTiming

if TYPE_CHECKING:
    from lantern.backends import Transcriber

logger = get_logger("captions")

# Current spoken word highlighted gold #E8B04B (runbook Phase 4). ASS colours are
# &HBBGGRR&, so #E8B04B → &H4BB0E8&. Base text is white &H00FFFFFF&.
GOLD = "&H4BB0E8&"
WHITE = "&H00FFFFFF&"

MAX_WORDS_PER_BEAT = 3
BEAT_GAP_S = 0.45


class CaptionGenerationError(RuntimeError):
    pass


def group_words(words: list[WordTiming]) -> list[list[WordTiming]]:
    """Group words into 1–3-word beats, breaking on a >0.45 s pause."""
    if not words:
        return []
    groups: list[list[WordTiming]] = []
    current: list[WordTiming] = [words[0]]
    for word in words[1:]:
        if len(current) >= MAX_WORDS_PER_BEAT or word.start - current[-1].end > BEAT_GAP_S:
            groups.append(current)
            current = [word]
        else:
            current.append(word)
    groups.append(current)
    return groups


def _format_ass_time(seconds: float) -> str:
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = seconds % 60
    centis = int(round((secs - int(secs)) * 100))
    return f"{hours:d}:{minutes:02d}:{int(secs):02d}.{centis:02d}"


def _format_srt_time(seconds: float) -> str:
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    millis = int(round((seconds - int(seconds)) * 1000))
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"


def _beat_text(beat: list[WordTiming], active_index: int) -> str:
    """Render a beat with the word at ``active_index`` overridden to gold and the
    rest left at the base (white) colour."""
    parts: list[str] = []
    for index, word in enumerate(beat):
        if index == active_index:
            parts.append(f"{{\\c{GOLD}}}{word.word}{{\\c{WHITE}}}")
        else:
            parts.append(word.word)
    return " ".join(parts)


def render_ass(groups: list[list[WordTiming]]) -> str:
    """One Dialogue line per *word*, timed to that word's [start, end] so the gold
    highlight tracks the spoken word across the beat (karaoke-style)."""
    header = [
        "[Script Info]",
        "ScriptType: v4.00+",
        "PlayResX: 1080",
        "PlayResY: 1920",
        "ScaledBorderAndShadow: yes",
        "",
        "[V4+ Styles]",
        (
            "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, "
            "OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, "
            "ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, "
            "MarginL, MarginR, MarginV, Encoding"
        ),
        (
            "Style: Default,Arial,54,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,"
            "0,0,0,0,100,100,0,0,1,2,2,2,50,50,80,1"
        ),
        "",
        "[Events]",
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
    ]
    lines: list[str] = []
    for beat in groups:
        for active_index, word in enumerate(beat):
            text = _beat_text(beat, active_index)
            lines.append(
                f"Dialogue: 0,{_format_ass_time(word.start)},{_format_ass_time(word.end)},"
                f"Default,,0,0,0,,{text}"
            )
    return "\n".join(header + lines) + "\n"


def render_srt(groups: list[list[WordTiming]]) -> str:
    lines: list[str] = []
    for index, beat in enumerate(groups, start=1):
        lines.extend(
            [
                str(index),
                f"{_format_srt_time(beat[0].start)} --> {_format_srt_time(beat[-1].end)}",
                " ".join(w.word for w in beat),
                "",
            ]
        )
    return "\n".join(lines).strip() + "\n"


def generate_captions(video_dir: Path, transcriber: Transcriber) -> tuple[Path, Path]:
    """Transcribe the normalized VO into timed captions and write .ass + .srt.

    The transcriber is injected, so ``--dry-run`` swaps WhisperX for a mock that
    times the known script — the grouping and ASS/SRT rendering run for real.
    """
    voice_dir = video_dir / "voice"
    audio_path = next(voice_dir.glob("*_vo_norm.wav"), None)
    if audio_path is None:
        raise CaptionGenerationError("Normalized voice audio not found in voice/.")
    captions_dir = video_dir / "captions"
    captions_dir.mkdir(parents=True, exist_ok=True)
    ass_path = captions_dir / f"{video_dir.name}.ass"
    srt_path = captions_dir / f"{video_dir.name}.srt"

    log_event(logger, "captions.start", asset_id=video_dir.name, audio=audio_path.name)
    words = transcriber.transcribe(audio_path, captions_dir / "whisperx")
    if not words:
        raise CaptionGenerationError("Transcription produced no word timings.")
    groups = group_words(words)
    ass_path.write_text(render_ass(groups), encoding="utf-8")
    srt_path.write_text(render_srt(groups), encoding="utf-8")
    log_event(logger, "captions.done", asset_id=video_dir.name, beats=len(groups))
    return ass_path, srt_path
