from __future__ import annotations

from datetime import datetime
from pathlib import Path

from lantern.config import get_settings
from lantern.models import ShotList
from lantern.utils import load_yaml, run_command


class AssembleError(RuntimeError):
    pass


def _load_shotlist(video_dir: Path) -> ShotList:
    shotlist_path = video_dir / "shotlist.yaml"
    if not shotlist_path.exists():
        raise AssembleError(f"Missing shotlist.yaml in {video_dir}")
    data = load_yaml(shotlist_path)
    return ShotList.model_validate(data)


def _choose_single_media(path: Path, extensions: list[str]) -> Path:
    candidates = [p for ext in extensions for p in path.glob(f"*.{ext}")]
    if len(candidates) == 1:
        return candidates[0]
    if not candidates:
        raise AssembleError(f"No media files found in {path}")
    raise AssembleError(f"Multiple media files found in {path}; expected exactly one.")


def _build_concat_file(video_dir: Path, shotlist: ShotList) -> Path:
    approved_dir = video_dir / "clips" / "approved"
    concat_txt = video_dir / "exports" / "concat_list.txt"
    concat_txt.parent.mkdir(parents=True, exist_ok=True)
    with concat_txt.open("w", encoding="utf-8") as handle:
        for item in shotlist.items:
            clip_path = approved_dir / f"{item.clip_id}.mp4"
            if not clip_path.exists():
                raise AssembleError(f"Approved clip missing: {clip_path}")
            handle.write(f"file '{clip_path.as_posix()}'\n")
    return concat_txt


def _ffmpeg_concat_list(list_path: Path, output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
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
            str(list_path),
            "-c:v",
            "libx264",
            "-preset",
            "slow",
            "-crf",
            "18",
            "-vf",
            "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            str(output_path),
        ]
    )
    if code != 0:
        raise AssembleError("Failed to concat approved clips. " + stderr)


def _concat_extra_asset(asset_path: Path, main_path: Path, output_path: Path) -> None:
    if not asset_path.exists():
        raise AssembleError(f"Asset not found: {asset_path}")
    list_file = output_path.parent / "asset_concat.txt"
    list_file.write_text(
        f"file '{asset_path.as_posix()}'\nfile '{main_path.as_posix()}'\n",
        encoding="utf-8",
    )
    command = [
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
        str(output_path),
    ]
    code, _, stderr = run_command(command)
    if code != 0:
        raise AssembleError("Failed to prepend/append asset to timeline. " + stderr)


def _mix_audio_and_burn_captions(
    visual_path: Path,
    voice_path: Path,
    music_path: Path,
    captions_path: Path,
    output_path: Path,
    target_i: int,
) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    filter_complex = (
        "[2:a]volume=0.17[a_music];"
        "[1:a]volume=1.0[a_voice];"
        "[a_voice][a_music]amix=inputs=2:duration=longest:dropout_transition=0[aout]"
    )
    command = [
        "ffmpeg",
        "-hide_banner",
        "-nostats",
        "-y",
        "-i",
        str(visual_path),
        "-i",
        str(voice_path),
        "-i",
        str(music_path),
        "-filter_complex",
        filter_complex,
        "-map",
        "0:v",
        "-map",
        "[aout]",
        "-vf",
        f"subtitles={captions_path.as_posix()}",
        "-af",
        f"loudnorm=I={target_i}:TP=-1:LRA=7",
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
        str(output_path),
    ]
    code, _, stderr = run_command(command)
    if code != 0:
        raise AssembleError("Failed to render final edit. " + stderr)


def _verify_export(path: Path) -> None:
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
        raise AssembleError(f"ffprobe failed for {path}. {stderr}")
    import json

    data = json.loads(stdout)
    streams = data.get("streams", [])
    if not streams:
        raise AssembleError(f"Could not read video stream from {path}.")
    width = int(streams[0].get("width", 0))
    height = int(streams[0].get("height", 0))
    if width != 1080 or height != 1920:
        raise AssembleError(f"Export resolution is {width}x{height}; expected 1080x1920.")


def assemble_video(video_dir: Path, dry_run: bool = False) -> tuple[Path, Path]:
    if dry_run:
        export_dir = video_dir / "exports"
        export_dir.mkdir(parents=True, exist_ok=True)
        placeholder = export_dir / f"mythology_00000000_{video_dir.name}_v1.mp4"
        placeholder.write_text("dry run", encoding="utf-8")
        tiktok = export_dir / f"mythology_00000000_{video_dir.name}_v1_tiktok.mp4"
        tiktok.write_text("dry run", encoding="utf-8")
        return placeholder, tiktok

    shotlist = _load_shotlist(video_dir)
    concat_list = _build_concat_file(video_dir, shotlist)
    concatenated = video_dir / "exports" / "timeline.mp4"
    _ffmpeg_concat_list(concat_list, concatenated)
    settings = get_settings()
    visual_path = concatenated
    if video_dir.name.startswith("LF"):
        if not settings.sting_long_form_path:
            raise AssembleError("STING_LONG_FORM_PATH is not configured.")
        prepended = video_dir / "exports" / "timeline_with_sting.mp4"
        _concat_extra_asset(settings.sting_long_form_path, concatenated, prepended)
        visual_path = prepended
    else:
        if not settings.name_card_short_path:
            raise AssembleError("NAME_CARD_SHORT_PATH is not configured.")
        appended = video_dir / "exports" / "timeline_with_namecard.mp4"
        _concat_extra_asset(settings.name_card_short_path, concatenated, appended)
        visual_path = appended
    voice_path = next((video_dir / "voice").glob(f"{video_dir.name}_vo_norm.wav"), None)
    if voice_path is None:
        raise AssembleError("Normalized voice file not found.")
    music_path = _choose_single_media(video_dir / "music", ["wav", "mp3", "m4a", "aac"])
    captions_path = next((video_dir / "captions").glob("*.ass"), None)
    if captions_path is None:
        raise AssembleError("Caption file not found in captions/." )
    basename = f"mythology_{datetime.now():%Y%m%d}_{video_dir.name}_v1"
    export_dir = video_dir / "exports"
    export_dir.mkdir(parents=True, exist_ok=True)
    final_path = export_dir / f"{basename}.mp4"
    _mix_audio_and_burn_captions(
        visual_path=visual_path,
        voice_path=voice_path,
        music_path=music_path,
        captions_path=captions_path,
        output_path=final_path,
        target_i=-14,
    )
    _verify_export(final_path)
    tiktok_path = export_dir / f"{basename}_tiktok.mp4"
    _mix_audio_and_burn_captions(
        visual_path=visual_path,
        voice_path=voice_path,
        music_path=music_path,
        captions_path=captions_path,
        output_path=tiktok_path,
        target_i=-16,
    )
    _verify_export(tiktok_path)
    return final_path, tiktok_path
